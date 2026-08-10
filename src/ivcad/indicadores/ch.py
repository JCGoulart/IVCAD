"""Dimensão 6: Condições Habitacionais (CH) — 14 indicadores.

Regra geral: famílias em domicílio particular improvisado (espécie 2) ou em
situação de rua recebem 1 em todos os indicadores CH3–CH14.

Exceção oficial do CH2: o domicílio coletivo (espécie 3) tem precedência e
recebe CH2 = 0, inclusive quando há situação de rua ou alta densidade.
"""

import polars as pl

from ._comum import COD_FAMILIAR, COLUNAS_COMUNS, IDADE, preparar_datas_idade

_ESPECIE = "d.cod_especie_domic_fam"
_MARC_SIT_RUA_D = "d.marc_sit_rua"
_MARC_SIT_RUA_P = "p.marc_sit_rua"
_QTD_PESSOAS = "d.qtd_pessoas_domic_fam"
_QTD_COMODOS_DORM = "d.qtd_comodos_dormitorio_fam"
_ALUGUEL = "d.val_desp_aluguel_fam"
_RENDA_PC = "d.vlr_renda_media_fam"
_PISO = "d.cod_material_piso_fam"
_PAREDE = "d.cod_material_domic_fam"
_AGUA = "d.cod_abaste_agua_domic_fam"
_BANHEIRO = "d.cod_banheiro_domic_fam"
_ESGOTO = "d.cod_escoa_sanitario_domic_fam"
_LIXO = "d.cod_destino_lixo_domic_fam"
_ILUMINACAO = "d.cod_iluminacao_domic_fam"

COLUNAS_NECESSARIAS = [
    *COLUNAS_COMUNS,
    _ESPECIE,
    _MARC_SIT_RUA_D,
    _MARC_SIT_RUA_P,
    _QTD_PESSOAS,
    _QTD_COMODOS_DORM,
    _ALUGUEL,
    _RENDA_PC,
    _PISO,
    _PAREDE,
    _AGUA,
    _BANHEIRO,
    _ESGOTO,
    _LIXO,
    _ILUMINACAO,
]

_INDICADORES = [f"CH{i}" for i in range(1, 15)]


def _construir(lf: pl.LazyFrame) -> pl.LazyFrame:
    """Monta o pipeline lazy completo da dimensão CH."""
    rua_ou_improvisado = (
        (pl.col(_ESPECIE).cast(pl.Utf8) == "2")
        | (pl.col(_MARC_SIT_RUA_D).cast(pl.Utf8) == "1")
        | (pl.col(_MARC_SIT_RUA_P).cast(pl.Utf8) == "1")
    ).fill_null(False)
    permanente = (pl.col(_ESPECIE).cast(pl.Utf8) == "1").fill_null(False)

    pessoas = pl.col(_QTD_PESSOAS).cast(pl.Float64)
    renda_pc = pl.col(_RENDA_PC).cast(pl.Float64)
    aluguel = pl.col(_ALUGUEL).cast(pl.Float64)
    renda_familiar = renda_pc * pessoas

    densidade_alta = (
        pl.col(_QTD_PESSOAS).cast(pl.Float64)
        / pl.col(_QTD_COMODOS_DORM).cast(pl.Float64)
        > 3
    ).fill_null(False)
    renda_zero_ou_aluguel_acima_30 = (
        (renda_familiar <= 0) | (aluguel > renda_familiar * 0.30)
    ).fill_null(False)
    aluguel_ou_renda_zero = ((aluguel > 0) | (renda_pc <= 0)).fill_null(False)
    piso_precario = pl.col(_PISO).cast(pl.Utf8).is_in(("1", "3", "7")).fill_null(False)
    parede_precaria = pl.col(_PAREDE).cast(pl.Utf8).is_in(("5", "6", "7", "8")).fill_null(False)

    return (
        lf.select(COLUNAS_NECESSARIAS)
        .pipe(preparar_datas_idade)
        .with_columns(
            rua_ou_improvisado.alias("_rua_ou_improvisado"),
            (pl.col(_ESPECIE).cast(pl.Utf8) == "3").fill_null(False).alias("_coletivo"),
            densidade_alta.alias("_densidade_alta"),
            (permanente & renda_zero_ou_aluguel_acima_30).alias("_ch3_base"),
            (permanente & aluguel_ou_renda_zero).alias("_ch4_base"),
            (permanente & piso_precario & parede_precaria).alias("_ch5_base"),
            (permanente & (piso_precario | parede_precaria)).alias("_ch6_base"),
            (pl.col(_AGUA).cast(pl.Utf8).is_in(("2", "3", "4"))).fill_null(False).alias("_ch7_base"),
            (pl.col(_AGUA).cast(pl.Utf8) == "4").fill_null(False).alias("_ch8_base"),
            (pl.col(_BANHEIRO).cast(pl.Utf8) == "2").fill_null(False).alias("_ch9_base"),
            (
                (pl.col(_BANHEIRO).cast(pl.Utf8) == "1")
                & pl.col(_ESGOTO).cast(pl.Utf8).is_in(("3", "4", "5", "6"))
            ).fill_null(False).alias("_ch10_base"),
            pl.col(_LIXO).cast(pl.Utf8).is_in(("2", "3", "4", "5", "6")).fill_null(False).alias("_ch11_base"),
            pl.col(_LIXO).cast(pl.Utf8).is_in(("3", "4", "5", "6")).fill_null(False).alias("_ch12_base"),
            pl.col(_ILUMINACAO).cast(pl.Utf8).is_in(("3", "4", "5", "6")).fill_null(False).alias("_ch13_base"),
            pl.col(_ILUMINACAO).cast(pl.Utf8).is_in(("4", "5", "6")).fill_null(False).alias("_ch14_base"),
        )
        .group_by(COD_FAMILIAR)
        .agg(
            pl.col("_rua_ou_improvisado").any().cast(pl.Int8).alias("CH1"),
            # CH2: collective households receive 0; otherwise rua/improvisado or density > 3.
            pl.when(pl.col("_coletivo").any())
            .then(pl.lit(0))
            .otherwise(
                pl.col("_rua_ou_improvisado").any() | pl.col("_densidade_alta").any()
            )
            .cast(pl.Int8)
            .alias("CH2"),
            *[
                (
                    pl.col("_rua_ou_improvisado").any()
                    | pl.col(f"_ch{i}_base").any()
                ).cast(pl.Int8).alias(f"CH{i}")
                for i in range(3, 15)
            ],
        )
        .with_columns(
            (pl.sum_horizontal([pl.col(c) for c in _INDICADORES]) / 14).alias("CH")
        )
        .select([COD_FAMILIAR, *_INDICADORES, "CH"])
        .sort(COD_FAMILIAR)
    )


def calcular(df: pl.DataFrame | pl.LazyFrame) -> pl.DataFrame:
    """Calcula CH1..CH14 e o índice CH por família."""
    lf = df.lazy() if isinstance(df, pl.DataFrame) else df

    # Alguns extratos do CECAD não têm d.marc_sit_rua (apenas p.marc_sit_rua).
    # Nesse caso, derivamos: a família está em situação de rua se QUALQUER
    # membro estiver (marc_sit_rua == '1').
    if "d.marc_sit_rua" not in lf.collect_schema().names():
        rua_por_familia = (
            lf.group_by("d.cod_familiar_fam")
            .agg(
                pl.col("p.marc_sit_rua")
                .cast(pl.Utf8)
                .eq("1")
                .any()
                .cast(pl.Int8)
                .cast(pl.Utf8)
                .alias("d.marc_sit_rua")
            )
        )
        lf = lf.join(rua_por_familia, on="d.cod_familiar_fam", how="left")
        lf = lf.with_columns(pl.col("d.marc_sit_rua").fill_null("0"))

    return _construir(lf).collect(engine="streaming")
