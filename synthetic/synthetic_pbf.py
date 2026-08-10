"""Gerador fictício da folha de pagamento do PBF (Programa Bolsa Família).

Produz um CSV com o mesmo esquema das folhas oficiais do Cadastro Único,
com colunas em encoding compatível com utf8-lossy (acentos substituídos
por caractere de substituição, como ocorre na leitura de CSVs Latin1).

Quando a lista de NIS fornecida é vazia, é gerado um CSV apenas com
cabeçalho (header-only), sem linhas de dados.  O DataFrame retornado
por ``gerar_pbf_df`` terá ``height == 0`` mas preservará as colunas do
esquema oficial.

Uso:
    from synthetic.synthetic_pbf import gerar_pbf, gerar_pbf_df
    gerar_pbf(nis_lista, "pbf_sintetico.csv", seed=42)

    df = gerar_pbf_df(nis_lista, seed=42)
    escrever_pbf(df, "pbf_sintetico.csv")
"""

from __future__ import annotations

import csv
import os
from typing import Sequence

import numpy as np
import polars as pl

from synthetic._utils import (
    UFProfile,
    get_uf_distribution,
    escolher_municipio,
    gerar_cpf,
    pick,
)

COMPETENCIA = "202606"

# Colunas com nomes garbled (simulando Latin1 → utf8-lossy)
COLUNAS = [
    "M\ufffdS COMPET\ufffdNCIA",
    "UF",
    "CM-SDIGO MUNICM-MPIO SIAFI",
    "NOME MUNICM-MPIO",
    "CPF FAVORECIDO",
    "NIS FAVORECIDO",
    "NOME FAVORECIDO",
    "VALOR PARCELA",
]

VALOR_MIN = 50.0
VALOR_MAX = 2000.0

_EMPTY_DF = pl.DataFrame(schema={col: pl.Utf8 for col in COLUNAS})


def gerar_pbf_df(
    nis_lista: Sequence[str],
    seed: int = 42,
    *,
    uf_profile: UFProfile = "legacy",
) -> pl.DataFrame:
    """Generate a Polars DataFrame with the PBF payroll schema.

    Args:
        nis_lista: NIS values to use as beneficiaries.  If empty the returned
            DataFrame has zero rows but preserves the full column schema
            (header-only, valid CSV).
        seed: RNG seed for reproducibility.
        uf_profile: UF distribution profile — ``"legacy"`` (default) uses the
            historical table; ``"corrected"`` replaces the second ``RR`` slot
            with ``DF``.  Invalid values raise ``ValueError``.

    Returns:
        DataFrame with columns matching the official PBF CSV schema.
        Values in ``VALOR PARCELA`` use Brazilian decimal format (comma).
    """
    rng = np.random.default_rng(seed)
    nis = list(nis_lista)
    uf_vals, uf_pesos = get_uf_distribution(uf_profile, programa="pbf")
    if not nis:
        return _EMPTY_DF

    records: list[dict[str, str]] = []
    for nis_num in nis:
        n_parcelas = int(rng.integers(1, 4))
        for _ in range(n_parcelas):
            uf = pick(rng, uf_vals, uf_pesos)
            cod_siafi, nome_mun = escolher_municipio(uf, rng)
            cpf = gerar_cpf(rng)
            valor = rng.uniform(VALOR_MIN, VALOR_MAX)
            records.append(
                {
                    COLUNAS[0]: COMPETENCIA,
                    COLUNAS[1]: uf,
                    COLUNAS[2]: cod_siafi,
                    COLUNAS[3]: nome_mun,
                    COLUNAS[4]: cpf,
                    COLUNAS[5]: nis_num,
                    COLUNAS[6]: f"Beneficiario {nis_num}",
                    COLUNAS[7]: f"{valor:.2f}".replace(".", ","),
                }
            )

    return pl.DataFrame(records)


def escrever_pbf(df: pl.DataFrame, caminho_saida: str) -> None:
    """Write a PBF DataFrame to CSV with the official delimiter/encoding.

    Args:
        df: DataFrame produced by :func:`gerar_pbf_df`.
        caminho_saida: Output CSV file path.
    """
    os.makedirs(os.path.dirname(caminho_saida) or ".", exist_ok=True)
    with open(caminho_saida, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";", quotechar='"', quoting=csv.QUOTE_MINIMAL)
        writer.writerow(COLUNAS)
        for row in df.iter_rows():
            writer.writerow(row)


def gerar_pbf(
    nis_lista: Sequence[str],
    caminho_saida: str,
    seed: int = 42,
    *,
    uf_profile: UFProfile = "legacy",
) -> None:
    """Gera um CSV fictício da folha de pagamento do PBF.

    Args:
        nis_lista: Lista de NIS que serão usados como beneficiários.
            Se vazia, gera um CSV apenas com cabeçalho (header-only).
        caminho_saida: Caminho do arquivo CSV de saída.
        seed: Semente para reprodutibilidade.
        uf_profile: Perfil de distribuição de UF — ``"legacy"``
            (padrão) usa a tabela histórica; ``"corrected"`` substitui
            a segunda entrada ``RR`` por ``DF``.
    """
    df = gerar_pbf_df(nis_lista, seed=seed, uf_profile=uf_profile)
    escrever_pbf(df, caminho_saida)
