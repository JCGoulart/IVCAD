"""IVCAD — Índice de Vulnerabilidade das Famílias do Cadastro Único.

Indicador sintético (IN084) que mensura o nível de vulnerabilidade social
de cada família cadastrada no Cadastro Único, agregando 40 indicadores
binários em 6 dimensões.
"""

__version__ = "0.1.0"

from .ivcad import calcular


def calcular_arquivo(
    caminho: str,
    pbf: str | None = None,
    bpc: str | None = None,
) -> "pl.DataFrame":
    """Calcula o IVCAD a partir de um arquivo Parquet ou CSV.

    Args:
        caminho: Caminho para o arquivo de entrada (CECAD 2.0).
        pbf: Caminho opcional para a folha do PBF (CSV).
        bpc: Caminho opcional para a folha do BPC (CSV).

    Returns:
        DataFrame com o IVCAD e as 6 dimensões por família.
    """
    import polars as pl
    from .indicadores import dr

    if str(caminho).endswith(".parquet"):
        df = pl.scan_parquet(caminho)  # lazy — evita carregar tudo em RAM
    else:
        df = pl.read_csv(caminho)

    pbf_lf = None
    bpc_lf = None
    if pbf:
        pbf_lf = dr.carregar_pbf(pbf)
    if bpc:
        bpc_lf = dr.carregar_bpc(bpc)

    return calcular(df, pbf_lf=pbf_lf, bpc_lf=bpc_lf)


__all__ = ["__version__", "calcular", "calcular_arquivo"]
