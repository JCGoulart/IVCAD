"""Testes da dimensão DPI — Desenvolvimento na Primeira Infância.

Os testes usam DataFrames sintéticos com a data de referência fixa
``2026-05-08``, de modo que as idades são conhecidas exatamente:

    nascimento 2026-05-08 → 0 anos     nascimento 2020-05-08 → 6 anos
    nascimento 2023-05-08 → 3 anos     nascimento 2019-05-08 → 7 anos
    nascimento 2022-05-08 → 4 anos

``p.ind_frequenta_escola_memb``: 1 = Sim, rede pública; 2 = Sim, rede
particular; 3 = Não, já frequentou; 4 = Nunca frequentou.
``p.cod_parentesco_rf_pessoa``: 3 = Filho(a); 4 = Enteado(a); demais = outro
vínculo (1 = RF, 2 = Cônjuge, 5 = Neto(a), ... 11 = Não parente).
"""

import polars as pl
import pytest

from ivcad.indicadores import dpi

REF = "2026-05-08"

COD = "d.cod_familiar_fam"


def _montar(familias: list[list[dict]]) -> pl.DataFrame:
    """Constrói um DataFrame de pessoas a partir de listas de famílias.

    Cada família é uma lista de pessoas; cada pessoa é um dict com as chaves
    ``nasc`` (YYYY-MM-DD), ``frequenta`` (1-4) e ``parentesco`` (1-11).
    """
    linhas = []
    for i, familia in enumerate(familias, start=1):
        for p in familia:
            linhas.append(
                {
                    COD: f"F{i:06d}",
                    "d.ref_cad": REF,
                    "p.dta_nasc_pessoa": p["nasc"],
                    "p.ind_frequenta_escola_memb": str(p["frequenta"]),
                    "p.cod_parentesco_rf_pessoa": str(p["parentesco"]),
                }
            )
    return pl.DataFrame(linhas)


def _calcular(familias: list[list[dict]]) -> pl.DataFrame:
    return dpi.calcular(_montar(familias))


def _fam(familias: list[list[dict]], indice: int) -> dict:
    """Retorna a linha (dict) do resultado para a família de índice 1-based."""
    cod = f"F{indice:06d}"
    row = _calcular(familias).filter(pl.col(COD) == cod)
    assert row.height == 1, f"Família {cod} não encontrada ou duplicada"
    return row.to_dicts()[0]


# ---------------------------------------------------------------------------
# DPI1 — criança de 4 a 6 anos fora da escola (frequenta = 3 ou 4)
# ---------------------------------------------------------------------------


def test_dpi1_frequenta_3_ou_4():
    for frequenta in ("3", "4"):
        fam = [{"nasc": "2021-05-08", "frequenta": frequenta, "parentesco": 3}]  # 5 anos
        assert _fam([fam], 1)["DPI1"] == 1


def test_dpi1_frequenta_1_ou_2():
    for frequenta in ("1", "2"):
        fam = [{"nasc": "2021-05-08", "frequenta": frequenta, "parentesco": 3}]  # 5 anos
        assert _fam([fam], 1)["DPI1"] == 0


def test_dpi1_bordas_idade():
    # 3 anos fora da escola → DPI1 = 0 (mas DPI2 = 1)
    fam3 = [{"nasc": "2023-05-08", "frequenta": 3, "parentesco": 3}]
    assert _fam([fam3], 1)["DPI1"] == 0
    assert _fam([fam3], 1)["DPI2"] == 1
    # 4 anos fora da escola → DPI1 = 1
    fam4 = [{"nasc": "2022-05-08", "frequenta": 3, "parentesco": 3}]
    assert _fam([fam4], 1)["DPI1"] == 1
    # 6 anos fora da escola → DPI1 = 1
    fam6 = [{"nasc": "2020-05-08", "frequenta": 3, "parentesco": 3}]
    assert _fam([fam6], 1)["DPI1"] == 1
    # 7 anos fora da escola → DPI1 = 0
    fam7 = [{"nasc": "2019-05-08", "frequenta": 3, "parentesco": 3}]
    assert _fam([fam7], 1)["DPI1"] == 0


# ---------------------------------------------------------------------------
# DPI2 — criança de 0 a 6 anos fora da escola (frequenta = 3 ou 4)
# ---------------------------------------------------------------------------


def test_dpi2_bordas_idade():
    # 0 anos (bebê) nunca frequentou → DPI2 = 1
    fam0 = [{"nasc": "2026-05-08", "frequenta": 4, "parentesco": 3}]
    assert _fam([fam0], 1)["DPI2"] == 1
    # 6 anos fora da escola → DPI2 = 1
    fam6 = [{"nasc": "2020-05-08", "frequenta": 3, "parentesco": 3}]
    assert _fam([fam6], 1)["DPI2"] == 1
    # 7 anos fora da escola → DPI2 = 0
    fam7 = [{"nasc": "2019-05-08", "frequenta": 3, "parentesco": 3}]
    assert _fam([fam7], 1)["DPI2"] == 0


def test_dpi2_frequenta_1_ou_2():
    for frequenta in ("1", "2"):
        fam = [{"nasc": "2021-05-08", "frequenta": frequenta, "parentesco": 3}]  # 5 anos
        assert _fam([fam], 1)["DPI2"] == 0


# ---------------------------------------------------------------------------
# DPI3 — criança de 0 a 6 anos que não é filho(a)/enteado(a) do RF
# ---------------------------------------------------------------------------


def test_dpi3_parentesco_filho_ou_enteado():
    for parentesco in (3, 4):
        fam = [{"nasc": "2021-05-08", "frequenta": 1, "parentesco": parentesco}]  # 5 anos
        assert _fam([fam], 1)["DPI3"] == 0


def test_dpi3_parentesco_outro():
    # Neto(a), Outro parente e Não parente → DPI3 = 1
    for parentesco in (5, 10, 11):
        fam = [{"nasc": "2021-05-08", "frequenta": 1, "parentesco": parentesco}]  # 5 anos
        assert _fam([fam], 1)["DPI3"] == 1


def test_dpi3_fora_da_faixa_etaria():
    # 7 anos não-filho → DPI3 = 0 (fora de 0 a 6)
    fam = [{"nasc": "2019-05-08", "frequenta": 1, "parentesco": 5}]  # 7 anos, neto
    assert _fam([fam], 1)["DPI3"] == 0


def test_dpi3_independe_da_frequencia_escolar():
    # Mesma condição de parentesco com frequenta = 1 (frequenta escola) → DPI3 = 1
    fam = [{"nasc": "2021-05-08", "frequenta": 1, "parentesco": 5}]
    assert _fam([fam], 1)["DPI3"] == 1


def test_dpi3_detecta_em_familia_multipessoal():
    # Família: pai (RF), filho biológico e neto → DPI3 = 1 (neto presente)
    fam = [
        {"nasc": "1980-01-01", "frequenta": 1, "parentesco": 1},  # RF (adulto)
        {"nasc": "2021-05-08", "frequenta": 1, "parentesco": 3},  # filho
        {"nasc": "2022-05-08", "frequenta": 1, "parentesco": 5},  # neto, 4 anos
    ]
    assert _fam([fam], 1)["DPI3"] == 1


# ---------------------------------------------------------------------------
# Índice DPI
# ---------------------------------------------------------------------------


def test_indice_dpi_todos_um():
    # Criança de 5 anos, fora da escola (3), neto (5):
    # DPI1 = 1, DPI2 = 1, DPI3 = 1 → DPI = 1.0
    fam = [{"nasc": "2021-05-08", "frequenta": 3, "parentesco": 5}]
    assert _fam([fam], 1)["DPI"] == pytest.approx(1.0)


def test_indice_dpi_todos_zero():
    # Criança de 5 anos, frequenta escola (1), filho (3):
    # DPI1 = 0, DPI2 = 0, DPI3 = 0 → DPI = 0.0
    fam = [{"nasc": "2021-05-08", "frequenta": 1, "parentesco": 3}]
    assert _fam([fam], 1)["DPI"] == 0.0


def test_indice_dpi_parcial():
    # Criança de 5 anos, fora da escola (3), filho (3):
    # DPI1 = 1, DPI2 = 1, DPI3 = 0 → DPI = 2/3
    fam = [{"nasc": "2021-05-08", "frequenta": 3, "parentesco": 3}]
    assert _fam([fam], 1)["DPI"] == pytest.approx(2 / 3)


# ---------------------------------------------------------------------------
# Estrutura de saída
# ---------------------------------------------------------------------------


def test_saida_colunas_e_uma_linha_por_familia():
    fams = [
        [{"nasc": "2021-05-08", "frequenta": 3, "parentesco": 5}],
        [{"nasc": "1996-01-01", "frequenta": 1, "parentesco": 1}],  # adulto, sem crianças
    ]
    resultado = _calcular(fams)
    assert resultado.columns == [COD, "DPI1", "DPI2", "DPI3", "DPI"]
    assert resultado.height == 2
    assert all(resultado[c].dtype == pl.Int8 for c in ["DPI1", "DPI2", "DPI3"])
    assert resultado["DPI"].dtype == pl.Float64
    assert resultado["DPI"].is_between(0.0, 1.0).all()
