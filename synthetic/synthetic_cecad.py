"""Gerador de dados sintéticos de Cadastro Único (CECAD 2.0).

Produz um DataFrame polars com uma linha por pessoa, contendo todas as
colunas necessárias para o cálculo do IVCAD. Os valores são distribuídos
segundo padrões demográficos e socioeconômicos típicos da população
cadastrada no Cadastro Único.

A lógica de geração foi movida para ``synthetic.builder.CecadGenerator``.
Este módulo preserva a API pública ``gerar_cecad()`` como wrapper de
compatibilidade.

Uso:
    from synthetic.synthetic_cecad import gerar_cecad
    df = gerar_cecad(n_familias=1000, seed=42)
    df.write_parquet("cadunico_sintetico.parquet")
"""

from __future__ import annotations

import polars as pl

from synthetic.builder import CecadGenerator


def gerar_cecad(
    n_familias: int = 1000,
    seed: int = 42,
) -> pl.DataFrame:
    """Gera um DataFrame sintético de Cadastro Único.

    Args:
        n_familias: Número de famílias a gerar.
        seed: Semente para reprodutibilidade.

    Returns:
        DataFrame polars com uma linha por pessoa, contendo todas as
        colunas necessárias para o cálculo do IVCAD.
    """
    return CecadGenerator().generate(n_familias=n_familias, seed=seed)
