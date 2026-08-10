"""Dimensão 5: Disponibilidade de Recursos (DR) — 4 indicadores.

Mede o nível de fragilidade financeira e a dependência de programas de
transferência de renda.

Indicadores:
    DR1 — Família sem renda ou benefícios socioassistenciais.
    DR2 — Família em situação de pobreza mesmo considerando benefícios
          socioassistenciais (PBF).
    DR3 — Família em situação de pobreza se não considerar benefício
          PBF (Programa Bolsa Família).
    DR4 — Família em situação de pobreza se não considerar benefícios
          socioassistenciais (PBF e BPC).

Regras de cálculo:

* ``d.vlr_renda_media_fam``: renda familiar per capita (exclui PBF, inclui BPC).
* ``d.vlr_renda_total_fam``: renda total da família.
* ``d.marc_pbf``: família beneficiária do PBF (0 = Não, 1 = Sim).
* ``_pbf_valor``: total de PBF recebido pela pessoa (folha de pagamento).
* ``_bpc_valor``: total de BPC recebido pela pessoa (folha de pagamento).

Indicadores binários (0/1) por família:

* DR1: ``d.marc_pbf == '0'`` **e** ``d.vlr_renda_total_fam <= 0``.
* DR2: ``(pbf_total / n_membros + d.vlr_renda_media_fam) <= 218``.
* DR3: ``d.vlr_renda_media_fam <= 218``.
* DR4: ``(d.vlr_renda_media_fam - bpc_total / n_membros) <= 218``.

Índice final: ``DR = (DR1 + DR2 + DR3 + DR4) / 4``.

Memória
-------
Mesmo padrão das demais dimensões: ``calcular`` aceita ``pl.DataFrame`` ou
``pl.LazyFrame`` e coleta com ``engine="streaming"``.

As folhas de pagamento do PBF e do BPC (CSVs nacionais em Latin1) são
carregadas via ``carregar_pbf()`` / ``carregar_bpc()``, ambas com
``encoding='utf8-lossy'`` e processamento em streaming, com filtro
opcional de UF (ex.: ``uf='RJ'``).
"""

import polars as pl

from ._comum import COD_FAMILIAR

# Colunas do Cadastro Único necessárias para a dimensão DR
_COD_FAMILIAR = COD_FAMILIAR
_RENDA_MEDIA = "d.vlr_renda_media_fam"
_RENDA_TOTAL = "d.vlr_renda_total_fam"
_MARC_PBF = "d.marc_pbf"
_NIS = "p.num_nis_pessoa_atual"

COLUNAS_NECESSARIAS = [_COD_FAMILIAR, _RENDA_MEDIA, _RENDA_TOTAL, _MARC_PBF, _NIS]

# Colunas de saída
_INDICADORES = ["DR1", "DR2", "DR3", "DR4"]

# Pobreza: R$ 218.00 per capita (linha do Bolsa Família)
_LINHA_POBREZA = 218.0
COMPETENCIA_PADRAO = "202606"

# ---------------------------------------------------------------------------
# Folhas de pagamento — PBF e BPC
# ---------------------------------------------------------------------------

# Nomes das colunas nos CSVs (codificação Latin1 → utf8-lossy)
# Colunas ASCII ficam intactas; acentuadas (MÊS, BENEFICIÁRIO) usam � (U+FFFD)
_COL_COMPETENCIA = "M\ufffdS COMPET\ufffdNCIA"  # MÊS COMPETÊNCIA
_COL_UF = "UF"
_COL_VALOR_PARCELA = "VALOR PARCELA"
_COL_NIS_FAVORECIDO = "NIS FAVORECIDO"  # PBF
_COL_NIS_BENEFICIARIO = "NIS BENEFICI\ufffdRIO"  # BPC (BENEFICIÁRIO)
_COL_NIS_REPRESENTANTE = "NIS REPRESENTANTE LEGAL"  # BPC


def _ler_folha(caminho: str, uf: str | None, competencia: str) -> pl.LazyFrame:
    """Lê um CSV de folha de pagamento (Latin1), filtra competência/UF e parseia VALOR PARCELA.

    Filtra pela competência informada e UF (opcional). Converte
    ``"1621,00"`` (formato brasileiro) → 1621.0.
    """
    lf = pl.scan_csv(
        caminho,
        separator=";",
        has_header=True,
        quote_char='"',
        encoding="utf8-lossy",
        infer_schema=False,
    )
    lf = lf.filter(pl.col(_COL_COMPETENCIA) == competencia)
    if uf is not None:
        lf = lf.filter(pl.col(_COL_UF) == uf.upper())
    return lf.with_columns(
        pl.col(_COL_VALOR_PARCELA)
        .str.replace(",", ".", literal=True)
        .cast(pl.Float64, strict=False)
    )


def carregar_pbf(
    caminho: str,
    uf: str | None = None,
    competencia: str = COMPETENCIA_PADRAO,
) -> pl.LazyFrame:
    """Carrega a folha de pagamento do PBF e a prepara para join.

    Agrupa por ``NIS FAVORECIDO`` somando as parcelas (múltiplos MÊS
    REFERÊNCIA no mesmo MÊS COMPETÊNCIA).

    Returns:
        LazyFrame com ``_nis`` e ``_pbf_valor``.
    """
    lf = _ler_folha(caminho, uf, competencia)
    return lf.group_by(_COL_NIS_FAVORECIDO).agg(
        pl.col(_COL_VALOR_PARCELA).sum().alias("_pbf_valor")
    ).rename({_COL_NIS_FAVORECIDO: "_nis"})


def carregar_bpc(
    caminho: str,
    uf: str | None = None,
    competencia: str = COMPETENCIA_PADRAO,
) -> pl.LazyFrame:
    """Carrega a folha de pagamento do BPC e a prepara para join.

    Resolve o NIS da pessoa que recebe o benefício:

    * Se ``NIS BENEFICIÁRIO`` está preenchido → usa esse NIS
      (beneficiário direto: idosos, PCD adultos).
    * Senão → usa ``NIS REPRESENTANTE LEGAL`` (menores de 16 anos / PCD
      sob responsabilidade legal, o representante está na mesma família).

    Agrupa por NIS resolvido somando ``VALOR PARCELA``.

    Returns:
        LazyFrame com ``_nis`` e ``_bpc_valor``.
    """
    lf = _ler_folha(caminho, uf, competencia)
    lf = lf.with_columns(
        pl.when(
            pl.col(_COL_NIS_BENEFICIARIO).is_not_null()
            & (pl.col(_COL_NIS_BENEFICIARIO) != "")
        )
        .then(pl.col(_COL_NIS_BENEFICIARIO))
        .otherwise(pl.col(_COL_NIS_REPRESENTANTE))
        .alias("_nis")
    )
    # Linhas sem NIS resolvido não servem para o join
    lf = lf.filter(pl.col("_nis").is_not_null() & (pl.col("_nis") != ""))
    return lf.group_by("_nis").agg(
        pl.col(_COL_VALOR_PARCELA).sum().alias("_bpc_valor")
    )


# ---------------------------------------------------------------------------
# Pipeline DR
# ---------------------------------------------------------------------------


def _construir(
    lf: pl.LazyFrame,
    pbf_lf: pl.LazyFrame | None,
    bpc_lf: pl.LazyFrame | None,
) -> pl.LazyFrame:
    """Monta o pipeline lazy completo (cast, joins PBF/BPC, agregação, indicadores, índice)."""
    lf = lf.select(COLUNAS_NECESSARIAS).with_columns(
        pl.col(_NIS).cast(pl.Utf8).alias("_nis_cad"),
        pl.col(_RENDA_MEDIA).cast(pl.Float64, strict=False).alias("_renda_media"),
        pl.col(_RENDA_TOTAL).cast(pl.Float64, strict=False).fill_null(0.0).alias("_renda_total"),
    )

    # Join com PBF (DR2)
    if pbf_lf is not None:
        lf = lf.join(pbf_lf, left_on="_nis_cad", right_on="_nis", how="left")
        lf = lf.with_columns(pl.col("_pbf_valor").fill_null(0.0))
    else:
        lf = lf.with_columns(pl.lit(0.0).alias("_pbf_valor"))

    # Join com BPC (DR4)
    if bpc_lf is not None:
        lf = lf.join(bpc_lf, left_on="_nis_cad", right_on="_nis", how="left")
        lf = lf.with_columns(pl.col("_bpc_valor").fill_null(0.0))
    else:
        lf = lf.with_columns(pl.lit(0.0).alias("_bpc_valor"))

    # Flags por pessoa (d.* columns repeat per member; any() in agg is correct)
    lf = lf.with_columns(
        ((pl.col(_MARC_PBF).cast(pl.Utf8) == "0") & (pl.col("_renda_total") <= 0.0))
        .fill_null(False)
        .alias("_dr1"),
        (pl.col("_renda_media") <= _LINHA_POBREZA)
        .fill_null(False)
        .alias("_dr3"),
    )

    # Agregar por família
    resultado = lf.group_by(_COD_FAMILIAR).agg(
        pl.col("_dr1").any().cast(pl.Int8).alias("DR1"),
        pl.col("_dr3").any().cast(pl.Int8).alias("DR3"),
        pl.len().alias("_membros"),
        pl.col("_renda_media").first(),
        pl.col("_pbf_valor").sum().alias("_pbf_total"),
        pl.col("_bpc_valor").sum().alias("_bpc_total"),
    )

    # DR2: per-capita PBF + renda_media ≤ pobreza
    # DR4: renda_media - per-capita BPC ≤ pobreza
    resultado = resultado.with_columns(
        (
            (pl.col("_pbf_total") / pl.col("_membros").cast(pl.Float64))
            + pl.col("_renda_media")
        )
        .le(_LINHA_POBREZA)
        .cast(pl.Int8)
        .alias("DR2"),
        (
            pl.col("_renda_media")
            - (pl.col("_bpc_total") / pl.col("_membros").cast(pl.Float64))
        )
        .le(_LINHA_POBREZA)
        .cast(pl.Int8)
        .alias("DR4"),
    )

    # Índice DR
    resultado = resultado.with_columns(
        (pl.sum_horizontal([pl.col(c) for c in _INDICADORES]) / len(_INDICADORES)).alias("DR")
    )

    return resultado.select([_COD_FAMILIAR, *_INDICADORES, "DR"]).sort(_COD_FAMILIAR)


def calcular(
    df: pl.DataFrame | pl.LazyFrame,
    pbf_lf: pl.LazyFrame | None = None,
    bpc_lf: pl.LazyFrame | None = None,
) -> pl.DataFrame:
    """Calcula os 4 indicadores binários da dimensão DR e o índice DR.

    Args:
        df: DataFrame ou LazyFrame com os dados do Cadastro Único (uma linha
            por pessoa), contendo as colunas listadas em ``COLUNAS_NECESSARIAS``.
        pbf_lf: LazyFrame com a folha do PBF já processada
            (``carregar_pbf(caminho, uf='RJ')``). Se ``None``, DR2 assume
            ``_pbf_valor = 0``.
        bpc_lf: LazyFrame com a folha do BPC já processada
            (``carregar_bpc(caminho, uf='RJ')``). Se ``None``, DR4 assume
            ``_bpc_valor = 0``.

    Returns:
        DataFrame com uma linha por família e colunas:
        ``d.cod_familiar_fam``, ``DR1``..``DR4`` (0/1) e ``DR``
        (média aritmética dos 4 indicadores).
    """
    lf = df.lazy() if isinstance(df, pl.DataFrame) else df
    return _construir(lf, pbf_lf, bpc_lf).collect(engine="streaming")
