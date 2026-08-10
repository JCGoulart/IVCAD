"""Dimensão 1: Necessidade de Cuidados (NC) — 7 indicadores.

Avalia a sobrecarga do arranjo familiar em relação à dependência
de cuidados (crianças, idosos ou pessoas com deficiência).

Indicadores:
    NC1 — Presença de criança de 0 a 3 anos.
    NC2 — Presença de criança de 0 a 6 anos.
    NC3 — Presença de criança de 0 a 12 anos.
    NC4 — Presença de pessoa com alguma deficiência.
    NC5 — Presença de idoso de 60 anos ou mais.
    NC6 — Metade ou menos dos membros está em idade adulta (18 a 59 anos).
    NC7 — Metade ou menos dos membros é do sexo feminino e está em idade
          adulta (18 a 59 anos) e possuem membros com idade até 12 anos,
          com 60 anos ou mais, ou pessoa com deficiência.

Regras de cálculo:

* **IDADE** = diferença em anos completos (piso) entre ``d.ref_cad`` e
  ``p.dta_nasc_pessoa`` (ver ``_comum.py``).
* Cada linha do DataFrame de entrada é uma pessoa; a família é definida pelo
  ``d.cod_familiar_fam``.
* ``p.cod_deficiencia_memb`` é string: ``'1'`` = Sim (deficiência),
  ``'2'`` = Não.
* ``p.cod_sexo_pessoa`` é string: ``'1'`` = Masculino, ``'2'`` = Feminino.

Indicadores binários (0/1) por família:

* NC1: existe membro com ``0 <= IDADE <= 3``.
* NC2: existe membro com ``0 <= IDADE <= 6``.
* NC3: existe membro com ``0 <= IDADE <= 12``.
* NC4: existe membro com ``p.cod_deficiencia_memb == '1'``.
* NC5: existe membro com ``IDADE >= 60``.
* NC6: ``contagem(18 <= IDADE <= 59) / total_membros <= 0.5``.
* NC7: ``(existe IDADE <= 12) OR (existe IDADE >= 60) OR (existe deficiência)``
  **e** ``contagem(sexo feminino e 18 <= IDADE <= 59) / total_membros <= 0.5``.

Índice final da dimensão: ``NC = (NC1 + NC2 + NC3 + NC4 + NC5 + NC6 + NC7) / 7``.

Memória
-------
A função ``calcular`` aceita ``pl.DataFrame`` **ou** ``pl.LazyFrame``. Para
arquivos grandes (ex.: extração mensal do CECAD com centenas de colunas),
    passe um ``LazyFrame`` — ex.: ``pl.scan_parquet("raw/cadunico.parquet")`` —
com ``collect(engine="streaming")``: a seleção de colunas é empurrada
(projection pushdown) para o leitor de parquet, que decodifica apenas as
colunas necessárias, e o pipeline é processado em lotes (memória limitada
pelo tamanho do lote, não pelo arquivo inteiro).
"""

import polars as pl

from ._comum import COD_FAMILIAR, COLUNAS_COMUNS, IDADE, preparar_datas_idade

_COD_DEFICIENCIA = "p.cod_deficiencia_memb"
_COD_SEXO = "p.cod_sexo_pessoa"

# Únicas colunas do CadÚnico necessárias para a dimensão NC
COLUNAS_NECESSARIAS = [*COLUNAS_COMUNS, _COD_DEFICIENCIA, _COD_SEXO]

# Colunas internas (flags por pessoa) e colunas de saída
_INDICADORES = ["NC1", "NC2", "NC3", "NC4", "NC5", "NC6", "NC7"]


def _construir(lf: pl.LazyFrame) -> pl.LazyFrame:
    """Monta o pipeline lazy completo (projeção, IDADE, flags, agregação, índice)."""
    idade = pl.col(IDADE)
    return (
        lf.select(COLUNAS_NECESSARIAS)
        .pipe(preparar_datas_idade)
        .with_columns(
            idade.is_between(0, 3).fill_null(False).alias("_crianca_0_3"),
            idade.is_between(0, 6).fill_null(False).alias("_crianca_0_6"),
            idade.is_between(0, 12).fill_null(False).alias("_crianca_0_12"),
            (idade <= 12).fill_null(False).alias("_membro_ate_12"),
            idade.is_between(18, 59).fill_null(False).alias("_adulto_18_59"),
            (idade >= 60).fill_null(False).alias("_idoso_60"),
            (pl.col(_COD_DEFICIENCIA).cast(pl.Utf8) == "1").fill_null(False).alias("_deficiente"),
            ((pl.col(_COD_SEXO).cast(pl.Utf8) == "2") & idade.is_between(18, 59))
            .fill_null(False)
            .alias("_fem_adulto_18_59"),
        )
        .group_by(COD_FAMILIAR)
        .agg(
            pl.col("_crianca_0_3").any().cast(pl.Int8).alias("NC1"),
            pl.col("_crianca_0_6").any().cast(pl.Int8).alias("NC2"),
            pl.col("_crianca_0_12").any().cast(pl.Int8).alias("NC3"),
            pl.col("_deficiente").any().cast(pl.Int8).alias("NC4"),
            pl.col("_idoso_60").any().cast(pl.Int8).alias("NC5"),
            ((pl.col("_adulto_18_59").sum() / pl.len()) <= 0.5).cast(pl.Int8).alias("NC6"),
            (
                (pl.col("_membro_ate_12").any() | pl.col("_idoso_60").any() | pl.col("_deficiente").any())
                & ((pl.col("_fem_adulto_18_59").sum() / pl.len()) <= 0.5)
            )
            .cast(pl.Int8)
            .alias("NC7"),
        )
        .with_columns(
            (pl.sum_horizontal([pl.col(c) for c in _INDICADORES]) / len(_INDICADORES)).alias("NC")
        )
        .select([COD_FAMILIAR, *_INDICADORES, "NC"])
        .sort(COD_FAMILIAR)
    )


def calcular(df: pl.DataFrame | pl.LazyFrame) -> pl.DataFrame:
    """Calcula os 7 indicadores binários da dimensão NC e o índice NC.

    Args:
        df: DataFrame ou LazyFrame com os dados do Cadastro Único (uma linha
            por pessoa), contendo as colunas ``d.cod_familiar_fam``,
            ``d.ref_cad``, ``p.dta_nasc_pessoa``, ``p.cod_deficiencia_memb``
            e ``p.cod_sexo_pessoa``. Para arquivos grandes, passe um
            ``LazyFrame`` (``pl.scan_parquet``) — a coleta é feita com o
            engine de streaming (memory efficient).

    Returns:
        DataFrame com uma linha por família e colunas:
        ``d.cod_familiar_fam``, ``NC1``..``NC7`` (0/1) e ``NC``
        (média aritmética dos 7 indicadores).
    """
    lf = df.lazy() if isinstance(df, pl.DataFrame) else df
    return _construir(lf).collect(engine="streaming")
