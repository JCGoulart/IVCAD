"""Dimensão 4: Trabalho e Qualificação de Adultos (TQA) — 7 indicadores.

Analisa a inserção no mercado de trabalho formal/informal e o nível de
escolaridade dos adultos da residência (faixa 18 a 59 anos).

Indicadores:
    TQA1 — Presença de adulto analfabeto ou analfabeto funcional.
    TQA2 — Presença de adulto sem ensino fundamental completo.
    TQA3 — Presença de adulto sem ensino médio completo.
    TQA4 — Nenhum adulto ocupado.
    TQA5 — Nenhum adulto ocupado no setor formal.
    TQA6 — Nenhum adulto ocupado com rendimento do trabalho ≥ 1 SM.
    TQA7 — Nenhum adulto ocupado com rendimento do trabalho ≥ 2 SM.

Regras de cálculo:

* **IDADE** = diferença em anos completos (piso) — ver ``_comum.py``.
* **ANOS_ESTUDO** = anos completos de estudo — ver ``_comum.calcular_anos_estudo``.
* Faixa adulta: ``18 <= IDADE <= 59`` (comum a todos os indicadores).
* Renda = ``min(faixa_808, faixa_805)`` (estimativa conservadora).
  As faixas categóricas já codificam os thresholds de salário mínimo:
  4 = > ½ SM e ≤ 1 SM; 5 = > 1 SM e ≤ 2 SM; 6–7 = > 2 SM.

Indicadores binários (0/1) por família:

* TQA1: existe adulto com ``sabe_ler == '2'`` ou ``ANOS_ESTUDO <= 3``.
* TQA2: existe adulto com ``ANOS_ESTUDO < 8``.
* TQA3: existe adulto com ``ANOS_ESTUDO < 11``.
* TQA4: **nenhum** adulto ocupado.
* TQA5: **nenhum** adulto ocupado no setor formal.
* TQA6: **nenhum** adulto ocupado com renda ≥ 1 SM (faixa min ≥ 4).
* TQA7: **nenhum** adulto ocupado com renda ≥ 2 SM (faixa min ≥ 5).

Índice final: ``TQA = (TQA1 + ... + TQA7) / 7``.
"""

import polars as pl

from ._comum import (
    ANOS_ESTUDO,
    COD_ANO_SERIE_FREQUENTA,
    COD_ANO_SERIE_FREQUENTOU,
    COD_CURSO_FREQUENTA,
    COD_CURSO_FREQUENTOU,
    COD_FAMILIAR,
    COD_SABE_LER_ESCREVER,
    COLUNAS_COMUNS,
    IDADE,
    IND_FREQUENTA_ESCOLA,
    calcular_anos_estudo,
    preparar_datas_idade,
)

_COD_TRABALHOU = "p.cod_trabalhou_memb"
_COD_AFASTADO = "p.cod_afastado_trab_memb"
_COD_PRINCIPAL_TRAB = "p.cod_principal_trab_memb"
_FX_RENDA_808 = "p.fx_renda_individual_808"
_FX_RENDA_805 = "p.fx_renda_individual_805"

# Códigos de ocupação considerados setor formal
# 4 = Empregado com carteira; 6 = Trab. doméstico com carteira;
# 8 = Militar/servidor público; 10 = Estagiário; 11 = Aprendiz.
# A versão oficial 1.0.6 deixou de considerar 9 = Empregador como formal.
_SETOR_FORMAL = ("4", "6", "8", "10", "11")

# Únicas colunas do CadÚnico necessárias para a dimensão TQA
COLUNAS_NECESSARIAS = [
    *COLUNAS_COMUNS,
    IND_FREQUENTA_ESCOLA,
    COD_SABE_LER_ESCREVER,
    COD_CURSO_FREQUENTA,
    COD_ANO_SERIE_FREQUENTA,
    COD_CURSO_FREQUENTOU,
    COD_ANO_SERIE_FREQUENTOU,
    _COD_TRABALHOU,
    _COD_AFASTADO,
    _COD_PRINCIPAL_TRAB,
    _FX_RENDA_808,
    _FX_RENDA_805,
]

# Colunas de saída
_INDICADORES = ["TQA1", "TQA2", "TQA3", "TQA4", "TQA5", "TQA6", "TQA7"]


def _selecionar_colunas(lf: pl.LazyFrame) -> pl.LazyFrame:
    """Seleciona as colunas TQA e normaliza os nomes legados de renda."""
    nomes = set(lf.collect_schema().names())
    renda_808 = (
        _FX_RENDA_808
        if _FX_RENDA_808 in nomes
        else "fx_renda_individual_808"
    )
    renda_805 = (
        _FX_RENDA_805
        if _FX_RENDA_805 in nomes
        else "fx_renda_individual_805"
    )
    colunas = [
        *COLUNAS_COMUNS,
        IND_FREQUENTA_ESCOLA,
        COD_SABE_LER_ESCREVER,
        COD_CURSO_FREQUENTA,
        COD_ANO_SERIE_FREQUENTA,
        COD_CURSO_FREQUENTOU,
        COD_ANO_SERIE_FREQUENTOU,
        _COD_TRABALHOU,
        _COD_AFASTADO,
        _COD_PRINCIPAL_TRAB,
        pl.col(renda_808).alias(_FX_RENDA_808),
        pl.col(renda_805).alias(_FX_RENDA_805),
    ]
    return lf.select(colunas)


def _construir(lf: pl.LazyFrame) -> pl.LazyFrame:
    """Monta o pipeline lazy completo (projeção, IDADE, ANOS_ESTUDO, flags, agregação, índice)."""
    idade = pl.col(IDADE)
    anos_estudo = pl.col(ANOS_ESTUDO)
    adulto = idade.is_between(18, 59).fill_null(False)
    ocupado = (
        (pl.col(_COD_TRABALHOU).cast(pl.Utf8) == "1")
        | ((pl.col(_COD_TRABALHOU).cast(pl.Utf8) == "2") & (pl.col(_COD_AFASTADO).cast(pl.Utf8) == "1"))
    ).fill_null(False)

    return (
        _selecionar_colunas(lf)
        .pipe(preparar_datas_idade)
        .pipe(calcular_anos_estudo)
        .with_columns(
            # Renda: menor faixa entre 808 (12 meses) e 805 (último mês)
            pl.min_horizontal(
                pl.col(_FX_RENDA_808).cast(pl.Int64, strict=False),
                pl.col(_FX_RENDA_805).cast(pl.Int64, strict=False),
            ).alias("_renda_band"),
        )
        .with_columns(
            # TQA1: adulto analfabeto ou analfabeto funcional (≤ 3 anos estudo)
            (adulto & ((pl.col(COD_SABE_LER_ESCREVER).cast(pl.Utf8) == "2") | (anos_estudo <= 3)))
            .fill_null(False)
            .alias("_tqa1"),
            # TQA2: adulto sem fundamental completo (< 8 anos estudo)
            (adulto & (anos_estudo < 8)).fill_null(False).alias("_tqa2"),
            # TQA3: adulto sem médio completo (< 11 anos estudo)
            (adulto & (anos_estudo < 11)).fill_null(False).alias("_tqa3"),
            # TQA4: adulto ocupado (será negado no agg)
            (adulto & ocupado).fill_null(False).alias("_tqa4"),
            # TQA5: adulto ocupado no setor formal (será negado no agg)
            (adulto & ocupado & pl.col(_COD_PRINCIPAL_TRAB).cast(pl.Utf8).is_in(_SETOR_FORMAL))
            .fill_null(False)
            .alias("_tqa5"),
            # TQA6: adulto ocupado com renda ≥ 1 SM (faixa ≥ 4)
            (adulto & ocupado & (pl.col("_renda_band") >= 4))
            .fill_null(False)
            .alias("_tqa6"),
            # TQA7: adulto ocupado com renda ≥ 2 SM (faixa ≥ 5)
            (adulto & ocupado & (pl.col("_renda_band") >= 5))
            .fill_null(False)
            .alias("_tqa7"),
        )
        .group_by(COD_FAMILIAR)
        .agg(
            pl.col("_tqa1").any().cast(pl.Int8).alias("TQA1"),
            pl.col("_tqa2").any().cast(pl.Int8).alias("TQA2"),
            pl.col("_tqa3").any().cast(pl.Int8).alias("TQA3"),
            pl.col("_tqa4").any().not_().cast(pl.Int8).alias("TQA4"),
            pl.col("_tqa5").any().not_().cast(pl.Int8).alias("TQA5"),
            pl.col("_tqa6").any().not_().cast(pl.Int8).alias("TQA6"),
            pl.col("_tqa7").any().not_().cast(pl.Int8).alias("TQA7"),
        )
        .with_columns(
            (pl.sum_horizontal([pl.col(c) for c in _INDICADORES]) / len(_INDICADORES)).alias("TQA")
        )
        .select([COD_FAMILIAR, *_INDICADORES, "TQA"])
        .sort(COD_FAMILIAR)
    )


def calcular(df: pl.DataFrame | pl.LazyFrame) -> pl.DataFrame:
    """Calcula os 7 indicadores binários da dimensão TQA e o índice TQA.

    Args:
        df: DataFrame ou LazyFrame com os dados do Cadastro Único (uma linha
            por pessoa), contendo as colunas listadas em ``COLUNAS_NECESSARIAS``.
            Para arquivos grandes, passe um ``LazyFrame`` (``pl.scan_parquet``)
            — a coleta é feita com o engine de streaming (memory efficient).

    Returns:
        DataFrame com uma linha por família e colunas:
        ``d.cod_familiar_fam``, ``TQA1``..``TQA7`` (0/1) e ``TQA``
        (média aritmética dos 7 indicadores).
    """
    lf = df.lazy() if isinstance(df, pl.DataFrame) else df
    return _construir(lf).collect(engine="streaming")
