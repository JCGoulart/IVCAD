"""Proveniência e metadados dos resultados do IVCAD-CECAD."""

import json
from pathlib import Path
from typing import Final

import polars as pl
import pyarrow.parquet as parquet

VERSAO_METODOLOGIA_OFICIAL: Final[str] = "1.0.6"
IDENTIDADE_PROJETO: Final[str] = (
    "Reimplementação independente da metodologia IVCAD (IN084) para CECAD 2.0"
)
URL_FICHA_IN084: Final[str] = "https://wiki-sagi.mds.gov.br/home/DS/Cad/I/IN084"
URL_PAGINA_IVCAD: Final[str] = (
    "https://www.gov.br/mds/pt-br/orgaos/SAGICAD/dados-e-ferramentas-informacionais/ivcad"
)


def escrever_parquet_com_metadados(
    df: pl.DataFrame,
    caminho: str | Path,
    metadados: dict[str, str],
) -> None:
    """Escreve um DataFrame Parquet com metadados UTF-8 no schema."""
    tabela = df.to_arrow()
    novos = {
        **{
            f"ivcad.{chave}".encode(): valor.encode()
            for chave, valor in metadados.items()
        },
    }
    parquet.write_table(tabela.replace_schema_metadata(novos), caminho)


def metadados_resultado(
    referencia_cadunico: list[str],
    competencia_pbf: str | None,
    competencia_bpc: str | None,
) -> dict[str, str]:
    """Monta metadados públicos e reproduzíveis para um resultado."""
    return {
        "identidade": IDENTIDADE_PROJETO,
        "versao_metodologia_oficial_alvo": VERSAO_METODOLOGIA_OFICIAL,
        "referencia_cadunico": json.dumps(referencia_cadunico, ensure_ascii=False),
        "competencia_pbf": competencia_pbf or "não fornecida",
        "competencia_bpc": competencia_bpc or "não fornecida",
        "fontes": json.dumps(
            {
                "metodologia": URL_FICHA_IN084,
                "pagina_institucional": URL_PAGINA_IVCAD,
                "cadunico": "CECAD 2.0",
                "beneficios": "Portal da Transparência",
            },
            ensure_ascii=False,
        ),
        "sintaxe_oficial": "não pública; reconstrução a partir de documentação pública",
        "universo_calculado": "todas as famílias fornecidas; filtro oficial não aplicado",
        "adaptacoes": (
            "CECAD 2.0; folhas PBF/BPC do Portal da Transparência; "
            "competência configurável (padrão 202606); situação de rua por "
            "marc_sit_rua; TQA5 v1.0.6"
        ),
    }
