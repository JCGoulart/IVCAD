"""Dimensão 2: Desenvolvimento na Primeira Infância (DPI) — 3 indicadores.

Foca no acesso à educação infantil e nos vínculos de responsabilidade
familiar para crianças de 0 a 6 anos.

Indicadores:
    DPI1 — Possui criança de 4 a 6 anos que não frequenta ou nunca
           frequentou creche/pré-escola/escola.
    DPI2 — Possui criança de 0 a 6 anos que não frequenta ou nunca
           frequentou creche/pré-escola/escola.
    DPI3 — Possui criança de 0 a 6 anos que não seja filho ou enteado
           do responsável familiar.

Regras de cálculo:

* **IDADE** = diferença em anos completos (piso) entre ``d.ref_cad`` e
  ``p.dta_nasc_pessoa`` (ver ``_comum.py``).
* ``p.ind_frequenta_escola_memb`` é string: ``'1'`` = Sim, rede pública;
  ``'2'`` = Sim, rede particular; ``'3'`` = Não, já frequentou;
  ``'4'`` = Nunca frequentou.
* ``p.cod_parentesco_rf_pessoa`` é string: ``'3'`` = Filho(a) do RF,
  ``'4'`` = Enteado(a) do RF; demais valores (1, 2, 5..11) = outros vínculos.

Indicadores binários (0/1) por família (existe membro na condição):

* DPI1: ``4 <= IDADE <= 6`` **e** ``p.ind_frequenta_escola_memb in ('3', '4')``.
* DPI2: ``0 <= IDADE <= 6`` **e** ``p.ind_frequenta_escola_memb in ('3', '4')``.
* DPI3: ``0 <= IDADE <= 6`` **e**
  ``p.cod_parentesco_rf_pessoa not in ('3', '4')``.

Índice final da dimensão:
``DPI = (DPI1 + DPI2 + DPI3) / 3``.

Memória
-------
Mesmo padrão memory efficient das demais dimensões: ``calcular`` aceita
``pl.DataFrame`` ou ``pl.LazyFrame`` e coleta com ``engine="streaming"``
(projection pushdown + processamento em lotes).
"""

import polars as pl

from ._comum import (
    COD_FAMILIAR,
    COLUNAS_COMUNS,
    FORA_ESCOLA,
    IDADE,
    IND_FREQUENTA_ESCOLA,
    preparar_datas_idade,
)

_COD_PARENTESCO_RF = "p.cod_parentesco_rf_pessoa"

# Únicas colunas do CadÚnico necessárias para a dimensão DPI
COLUNAS_NECESSARIAS = [*COLUNAS_COMUNS, IND_FREQUENTA_ESCOLA, _COD_PARENTESCO_RF]

# Parentescos que contam como filho/enteado do RF:
# 3 = Filho(a); 4 = Enteado(a)
_FILHO_ENTEADO = ("3", "4")

# Colunas de saída
_INDICADORES = ["DPI1", "DPI2", "DPI3"]


def _construir(lf: pl.LazyFrame) -> pl.LazyFrame:
    """Monta o pipeline lazy completo (projeção, IDADE, flags, agregação, índice)."""
    idade = pl.col(IDADE)
    return (
        lf.select(COLUNAS_NECESSARIAS)
        .pipe(preparar_datas_idade)
        .with_columns(
            (idade.is_between(4, 6) & pl.col(IND_FREQUENTA_ESCOLA).cast(pl.Utf8).is_in(FORA_ESCOLA))
            .fill_null(False)
            .alias("_crianca_4_6_fora_escola"),
            (idade.is_between(0, 6) & pl.col(IND_FREQUENTA_ESCOLA).cast(pl.Utf8).is_in(FORA_ESCOLA))
            .fill_null(False)
            .alias("_crianca_0_6_fora_escola"),
            (idade.is_between(0, 6) & ~pl.col(_COD_PARENTESCO_RF).cast(pl.Utf8).is_in(_FILHO_ENTEADO))
            .fill_null(False)
            .alias("_crianca_0_6_nao_filho_rf"),
        )
        .group_by(COD_FAMILIAR)
        .agg(
            pl.col("_crianca_4_6_fora_escola").any().cast(pl.Int8).alias("DPI1"),
            pl.col("_crianca_0_6_fora_escola").any().cast(pl.Int8).alias("DPI2"),
            pl.col("_crianca_0_6_nao_filho_rf").any().cast(pl.Int8).alias("DPI3"),
        )
        .with_columns(
            (pl.sum_horizontal([pl.col(c) for c in _INDICADORES]) / len(_INDICADORES)).alias("DPI")
        )
        .select([COD_FAMILIAR, *_INDICADORES, "DPI"])
        .sort(COD_FAMILIAR)
    )


def calcular(df: pl.DataFrame | pl.LazyFrame) -> pl.DataFrame:
    """Calcula os 3 indicadores binários da dimensão DPI e o índice DPI.

    Args:
        df: DataFrame ou LazyFrame com os dados do Cadastro Único (uma linha
            por pessoa), contendo as colunas ``d.cod_familiar_fam``,
            ``d.ref_cad``, ``p.dta_nasc_pessoa``,
            ``p.ind_frequenta_escola_memb`` e ``p.cod_parentesco_rf_pessoa``.
            Para arquivos grandes, passe um ``LazyFrame`` (``pl.scan_parquet``)
            — a coleta é feita com o engine de streaming (memory efficient).

    Returns:
        DataFrame com uma linha por família e colunas:
        ``d.cod_familiar_fam``, ``DPI1``..``DPI3`` (0/1) e ``DPI``
        (média aritmética dos 3 indicadores).
    """
    lf = df.lazy() if isinstance(df, pl.DataFrame) else df
    return _construir(lf).collect(engine="streaming")
