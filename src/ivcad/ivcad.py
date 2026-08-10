"""Agregação final do IVCAD.

O IVCAD é a média aritmética simples dos índices das seis dimensões:

    IVCAD = (NC + DPI + DCA + TQA + DR + CH) / 6
"""

import polars as pl

from .indicadores import ch, dca, dpi, dr, nc, tqa

DIMENSOES = {
    "NC": nc,
    "DPI": dpi,
    "DCA": dca,
    "TQA": tqa,
    "DR": dr,
    "CH": ch,
}

COD_FAMILIAR = "d.cod_familiar_fam"
_INDICES = ["NC", "DPI", "DCA", "TQA", "DR", "CH"]


def calcular(
    df: pl.DataFrame | pl.LazyFrame,
    pbf_lf: pl.LazyFrame | None = None,
    bpc_lf: pl.LazyFrame | None = None,
) -> pl.DataFrame:
    """Calcula os indicadores, índices dimensionais e o IVCAD por família.

    ``pbf_lf`` e ``bpc_lf`` são folhas já processadas por
    ``dr.carregar_pbf`` e ``dr.carregar_bpc``. Quando omitidas, DR calcula
    os indicadores sem valores dessas folhas.
    """
    resultados = [
        nc.calcular(df),
        dpi.calcular(df),
        dca.calcular(df),
        tqa.calcular(df),
        dr.calcular(df, pbf_lf=pbf_lf, bpc_lf=bpc_lf),
        ch.calcular(df),
    ]

    resultado = resultados[0]
    for dimensao in resultados[1:]:
        resultado = resultado.join(dimensao, on=COD_FAMILIAR, how="inner")

    return (
        resultado.with_columns(
            (pl.sum_horizontal([pl.col(c) for c in _INDICES]) / len(_INDICES))
            .cast(pl.Float64)
            .alias("IVCAD")
        )
        .sort(COD_FAMILIAR)
    )
