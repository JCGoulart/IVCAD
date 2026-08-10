"""Gerador fictício da folha de pagamento do BPC (Benefício de Prestação Continuada).

Produz um CSV com o mesmo esquema das folhas oficiais do Cadastro Único,
com colunas em encoding compatível com utf8-lossy (acentos substituídos
por caractere de substituição, como ocorre na leitura de CSVs Latin1).

Quando a lista de NIS fornecida é vazia, é gerado um CSV apenas com
cabeçalho (header-only), sem linhas de dados.  O DataFrame retornado
por ``gerar_bpc_df`` terá ``height == 0`` mas preservará as colunas do
esquema oficial.

Uso:
    from synthetic.synthetic_bpc import gerar_bpc, gerar_bpc_df
    gerar_bpc(nis_lista, "bpc_sintetico.csv", seed=42)

    df = gerar_bpc_df(nis_lista, seed=42)
    escrever_bpc(df, "bpc_sintetico.csv")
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
    gerar_nis,
    pick,
)

COMPETENCIA = "202606"

# Colunas com nomes garbled (simulando Latin1 → utf8-lossy)
COLUNAS = [
    "M\ufffdS COMPET\ufffdNCIA",
    "UF",
    "CM-SDIGO MUNICM-MPIO SIAFI",
    "NOME MUNICM-MPIO",
    "NIS BENEFICI\ufffdRIO",
    "CPF BENEFICI\ufffdRIO",
    "NOME BENEFICI\ufffdRIO",
    "NIS REPRESENTANTE LEGAL",
    "CPF REPRESENTANTE LEGAL",
    "NOME REPRESENTANTE LEGAL",
    "NM-ZMERO BENEFM-MCIO",
    "BENEFM-MCIO CONCEDIDO JUDICIALMENTE",
    "VALOR PARCELA",
]

VALOR_MIN = 50.0
VALOR_MAX = 1621.0  # Teto do BPC

_EMPTY_DF = pl.DataFrame(schema={col: pl.Utf8 for col in COLUNAS})


def gerar_bpc_df(
    nis_lista: Sequence[str],
    seed: int = 42,
    *,
    uf_profile: UFProfile = "legacy",
) -> pl.DataFrame:
    """Generate a Polars DataFrame with the BPC payroll schema.

    Args:
        nis_lista: NIS values to use as beneficiaries.  If empty the returned
            DataFrame has zero rows but preserves the full column schema
            (header-only, valid CSV).
        seed: RNG seed for reproducibility.
        uf_profile: UF distribution profile — ``"legacy"`` (default) uses the
            historical table; ``"corrected"`` adds ``DF`` to the BPC
            distribution.  Invalid values raise ``ValueError``.

    Returns:
        DataFrame with columns matching the official BPC CSV schema.
        Values in ``VALOR PARCELA`` use Brazilian decimal format (comma).
    """
    rng = np.random.default_rng(seed)
    nis = list(nis_lista)
    uf_vals, uf_pesos = get_uf_distribution(uf_profile, programa="bpc")
    if not nis:
        return _EMPTY_DF

    records: list[dict[str, str]] = []
    for nis_num in nis:
        n_parcelas = int(rng.integers(1, 4))
        for _ in range(n_parcelas):
            uf = pick(rng, uf_vals, uf_pesos)
            cod_siafi, nome_mun = escolher_municipio(uf, rng)
            cpf_beneficiario = gerar_cpf(rng)
            # BPC pode ter NIS do beneficiário ou do representante legal
            if rng.random() < 0.7:
                nis_beneficiario = nis_num
                nis_representante = ""
                cpf_representante = ""
                nome_representante = ""
            else:
                nis_beneficiario = ""
                nis_representante = gerar_nis(rng)
                cpf_representante = gerar_cpf(rng)
                nome_representante = f"Representante {nis_representante}"

            valor = rng.uniform(VALOR_MIN, VALOR_MAX)
            records.append(
                {
                    COLUNAS[0]: COMPETENCIA,
                    COLUNAS[1]: uf,
                    COLUNAS[2]: cod_siafi,
                    COLUNAS[3]: nome_mun,
                    COLUNAS[4]: nis_beneficiario,
                    COLUNAS[5]: cpf_beneficiario,
                    COLUNAS[6]: f"Beneficiario {nis_num}",
                    COLUNAS[7]: nis_representante,
                    COLUNAS[8]: cpf_representante,
                    COLUNAS[9]: nome_representante,
                    COLUNAS[10]: "0",
                    COLUNAS[11]: "N",
                    COLUNAS[12]: f"{valor:.2f}".replace(".", ","),
                }
            )

    return pl.DataFrame(records)


def escrever_bpc(df: pl.DataFrame, caminho_saida: str) -> None:
    """Write a BPC DataFrame to CSV with the official delimiter/encoding.

    Args:
        df: DataFrame produced by :func:`gerar_bpc_df`.
        caminho_saida: Output CSV file path.
    """
    os.makedirs(os.path.dirname(caminho_saida) or ".", exist_ok=True)
    with open(caminho_saida, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";", quotechar='"', quoting=csv.QUOTE_MINIMAL)
        writer.writerow(COLUNAS)
        for row in df.iter_rows():
            writer.writerow(row)


def gerar_bpc(
    nis_lista: Sequence[str],
    caminho_saida: str,
    seed: int = 42,
    *,
    uf_profile: UFProfile = "legacy",
) -> None:
    """Gera um CSV fictício da folha de pagamento do BPC.

    Args:
        nis_lista: Lista de NIS que serão usados como beneficiários.
            Se vazia, gera um CSV apenas com cabeçalho (header-only).
        caminho_saida: Caminho do arquivo CSV de saída.
        seed: Semente para reprodutibilidade.
        uf_profile: Perfil de distribuição de UF — ``"legacy"``
            (padrão) usa a tabela histórica; ``"corrected"`` adiciona
            ``DF`` à distribuição do BPC.
    """
    df = gerar_bpc_df(nis_lista, seed=seed, uf_profile=uf_profile)
    escrever_bpc(df, caminho_saida)
