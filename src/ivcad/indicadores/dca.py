"""Dimensão 3: Desenvolvimento de Crianças e Adolescentes (DCA) — 5 indicadores.

Mede violações de direitos, trabalho infantil, evasão escolar e distorção
idade-série/analfabetismo na faixa de 7 a 17 anos.

Indicadores:
    DCA1 — Possui criança ou adolescente de 7 a 15 anos trabalhando.
    DCA2 — Possui adolescente de 15 a 17 anos fora da escola.
    DCA3 — Possui criança ou adolescente de 7 a 17 anos fora da escola.
    DCA4 — Possui criança ou adolescente de 10 a 17 anos analfabeto.
    DCA5 — Possui criança ou adolescente de 10 a 17 anos com mais de 2 anos
           de atraso escolar.

Regras de cálculo:

* **IDADE** = diferença em anos completos (piso) entre ``d.ref_cad`` e
  ``p.dta_nasc_pessoa`` (ver ``_comum.py``).
* **ANOS_ESTUDO** = anos completos de estudo, calculados pelo algoritmo
  de 3 passos em ``_comum.calcular_anos_estudo``.
* Todas as colunas usadas são string (ver mapeamento em ``_comum.py``).

Indicadores binários (0/1) por família (existe membro na condição):

* DCA1 — três condições em disjunção (menor de 16 anos trabalhando):
  - (a) ``IDADE < 16`` **e** ``p.ind_trabalho_infantil_pessoa == '1'``;
  - (b) ``10 <= IDADE <= 13`` **e**
    ``cod_trabalhou == '1' OR (cod_trabalhou == '2' AND cod_afastado == '1')``;
  - (c) ``14 <= IDADE <= 15`` **e**
    ``cod_trabalhou == '1' OR (cod_trabalhou == '2' AND cod_afastado == '1')``
    **e** ``p.cod_principal_trab_memb NOT IN ('10', '11')``.
* DCA2: ``15 <= IDADE <= 17`` **e** ``p.ind_frequenta_escola_memb`` fora
  da escola (``'3'``/``'4'``).
* DCA3: ``7 <= IDADE <= 17`` **e** ``p.ind_frequenta_escola_memb`` fora
  da escola (``'3'``/``'4'``).
* DCA4: ``10 <= IDADE <= 17`` **e** ``p.cod_sabe_ler_escrever_memb == '2'``.
* DCA5: ``10 <= IDADE <= 17`` **e** ``IDADE - (7 + ANOS_ESTUDO) > 2``
  (defasagem idade-série superior a 2 anos).

Índice final da dimensão: ``DCA = (DCA1 + ... + DCA5) / 5``.

Memória
-------
Mesmo padrão memory efficient das demais dimensões: ``calcular`` aceita
``pl.DataFrame`` ou ``pl.LazyFrame`` e coleta com ``engine="streaming"``
(projection pushdown + processamento em lotes).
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
    COLUNAS_ANOS_ESTUDO,
    COLUNAS_COMUNS,
    FORA_ESCOLA,
    IDADE,
    IND_FREQUENTA_ESCOLA,
    calcular_anos_estudo,
    preparar_datas_idade,
)

_IND_TRABALHO_INFANTIL = "p.ind_trabalho_infantil_pessoa"
_COD_TRABALHOU = "p.cod_trabalhou_memb"
_COD_AFASTADO = "p.cod_afastado_trab_memb"
_COD_PRINCIPAL_TRAB = "p.cod_principal_trab_memb"

# Únicas colunas do CadÚnico necessárias para a dimensão DCA
COLUNAS_NECESSARIAS = [
    *COLUNAS_COMUNS,
    IND_FREQUENTA_ESCOLA,
    COD_SABE_LER_ESCREVER,
    COD_CURSO_FREQUENTA,
    COD_ANO_SERIE_FREQUENTA,
    COD_CURSO_FREQUENTOU,
    COD_ANO_SERIE_FREQUENTOU,
    _IND_TRABALHO_INFANTIL,
    _COD_TRABALHOU,
    _COD_AFASTADO,
    _COD_PRINCIPAL_TRAB,
]

# Funções principais que NÃO configuram trabalho infantil para 14-15 anos:
# 10 = Estagiário; 11 = Aprendiz
_ESTAGIARIO_APRENDIZ = ("10", "11")

# Colunas de saída
_INDICADORES = ["DCA1", "DCA2", "DCA3", "DCA4", "DCA5"]


def _construir(lf: pl.LazyFrame) -> pl.LazyFrame:
    """Monta o pipeline lazy completo (projeção, IDADE, ANOS_ESTUDO, flags, agregação, índice)."""
    idade = pl.col(IDADE)
    anos_estudo = pl.col(ANOS_ESTUDO)
    trabalhou_ou_afastado = (pl.col(_COD_TRABALHOU).cast(pl.Utf8) == "1") | (
        (pl.col(_COD_TRABALHOU).cast(pl.Utf8) == "2") & (pl.col(_COD_AFASTADO).cast(pl.Utf8) == "1")
    )
    return (
        lf.select(COLUNAS_NECESSARIAS)
        .pipe(preparar_datas_idade)
        .pipe(calcular_anos_estudo)
        .with_columns(
            (
                ((idade < 16) & (pl.col(_IND_TRABALHO_INFANTIL).cast(pl.Utf8) == "1"))
                | (idade.is_between(10, 13) & trabalhou_ou_afastado)
                | (
                    idade.is_between(14, 15)
                    & trabalhou_ou_afastado
                    & ~pl.col(_COD_PRINCIPAL_TRAB).cast(pl.Utf8).is_in(_ESTAGIARIO_APRENDIZ)
                )
            )
            .fill_null(False)
            .alias("_menor_16_trabalhando"),
            (idade.is_between(15, 17) & pl.col(IND_FREQUENTA_ESCOLA).cast(pl.Utf8).is_in(FORA_ESCOLA))
            .fill_null(False)
            .alias("_adolescente_15_17_fora_escola"),
            (idade.is_between(7, 17) & pl.col(IND_FREQUENTA_ESCOLA).cast(pl.Utf8).is_in(FORA_ESCOLA))
            .fill_null(False)
            .alias("_crianca_adolescente_7_17_fora_escola"),
            (idade.is_between(10, 17) & (pl.col(COD_SABE_LER_ESCREVER).cast(pl.Utf8) == "2"))
            .fill_null(False)
            .alias("_crianca_adolescente_10_17_analfabeto"),
            (idade.is_between(10, 17) & ((idade - (7 + anos_estudo)) > 2))
            .fill_null(False)
            .alias("_defasagem_escolar"),
        )
        .group_by(COD_FAMILIAR)
        .agg(
            pl.col("_menor_16_trabalhando").any().cast(pl.Int8).alias("DCA1"),
            pl.col("_adolescente_15_17_fora_escola").any().cast(pl.Int8).alias("DCA2"),
            pl.col("_crianca_adolescente_7_17_fora_escola").any().cast(pl.Int8).alias("DCA3"),
            pl.col("_crianca_adolescente_10_17_analfabeto").any().cast(pl.Int8).alias("DCA4"),
            pl.col("_defasagem_escolar").any().cast(pl.Int8).alias("DCA5"),
        )
        .with_columns(
            (pl.sum_horizontal([pl.col(c) for c in _INDICADORES]) / len(_INDICADORES)).alias("DCA")
        )
        .select([COD_FAMILIAR, *_INDICADORES, "DCA"])
        .sort(COD_FAMILIAR)
    )


def calcular(df: pl.DataFrame | pl.LazyFrame) -> pl.DataFrame:
    """Calcula os 5 indicadores binários da dimensão DCA e o índice DCA.

    Args:
        df: DataFrame ou LazyFrame com os dados do Cadastro Único (uma linha
            por pessoa), contendo as colunas listadas em ``COLUNAS_NECESSARIAS``.
            Para arquivos grandes, passe um ``LazyFrame`` (``pl.scan_parquet``)
            — a coleta é feita com o engine de streaming (memory efficient).

    Returns:
        DataFrame com uma linha por família e colunas:
        ``d.cod_familiar_fam``, ``DCA1``..``DCA5`` (0/1) e ``DCA``
        (média aritmética dos 5 indicadores).
    """
    lf = df.lazy() if isinstance(df, pl.DataFrame) else df
    return _construir(lf).collect(engine="streaming")
