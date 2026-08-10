"""Tests for the CH dimension (CH1–CH14)."""

import polars as pl
import pytest

from ivcad.indicadores import ch

REF = "2026-05-08"
COD = "d.cod_familiar_fam"


def _montar(familias: list[list[dict]]) -> pl.DataFrame:
    linhas = []
    for i, familia in enumerate(familias, start=1):
        for p in familia:
            linhas.append({
                COD: f"F{i:06d}",
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": p.get("nasc", "1990-01-01"),
                "d.cod_especie_domic_fam": str(p.get("especie", 1)),
                "d.marc_sit_rua": str(p.get("marc_sit_rua_d", 0)),
                "p.marc_sit_rua": str(p.get("marc_sit_rua_p", 0)),
                "d.qtd_pessoas_domic_fam": str(p.get("qtd_pessoas", 1)),
                "d.qtd_comodos_dormitorio_fam": str(p.get("qtd_comodos_dorm", 1)),
                "d.val_desp_aluguel_fam": str(p.get("aluguel", 0)),
                "d.vlr_renda_media_fam": str(p.get("renda_pc", 100)),
                "d.cod_material_piso_fam": str(p.get("piso", 2)),
                "d.cod_material_domic_fam": str(p.get("parede", 1)),
                "d.cod_abaste_agua_domic_fam": str(p.get("agua", 1)),
                "d.cod_banheiro_domic_fam": str(p.get("banheiro", 1)),
                "d.cod_escoa_sanitario_domic_fam": str(p.get("esgoto", 1)),
                "d.cod_destino_lixo_domic_fam": str(p.get("lixo", 1)),
                "d.cod_iluminacao_domic_fam": str(p.get("iluminacao", 1)),
            })
    return pl.DataFrame(linhas)


def _calcular(familias: list[list[dict]]) -> pl.DataFrame:
    return ch.calcular(_montar(familias))


def _fam(familias: list[list[dict]], indice: int) -> dict:
    cod = f"F{indice:06d}"
    row = _calcular(familias).filter(pl.col(COD) == cod)
    assert row.height == 1
    return row.to_dicts()[0]


# CH1 and CH2

def test_ch1_conditions():
    assert _fam([[{"especie": 2}]], 1)["CH1"] == 1
    assert _fam([[{"marc_sit_rua_d": 1}]], 1)["CH1"] == 1
    assert _fam([[{"marc_sit_rua_p": 1}]], 1)["CH1"] == 1
    assert _fam([[{"especie": 1}]], 1)["CH1"] == 0


def test_ch1_multiperson_family():
    fam = [{"especie": 1}, {"marc_sit_rua_p": 1}]
    assert _fam([fam], 1)["CH1"] == 1


def test_ch2_collective_overrides_density_and_street():
    p = {"especie": 3, "marc_sit_rua_d": 1, "qtd_pessoas": 10, "qtd_comodos_dorm": 1}
    row = _calcular([[p]]).row(0, named=True)
    assert row["CH1"] == 1
    assert row["CH2"] == 0


def test_ch2_improvised_or_street():
    assert _fam([[{"especie": 2, "qtd_pessoas": 1}]], 1)["CH2"] == 1
    assert _fam([[{"marc_sit_rua_d": 1}]], 1)["CH2"] == 1
    assert _fam([[{"marc_sit_rua_p": 1}]], 1)["CH2"] == 1


def test_ch2_density_boundaries():
    assert _fam([[{"qtd_pessoas": 4, "qtd_comodos_dorm": 1}]], 1)["CH2"] == 1
    assert _fam([[{"qtd_pessoas": 3, "qtd_comodos_dorm": 1}]], 1)["CH2"] == 0
    assert _fam([[{"qtd_pessoas": 5, "qtd_comodos_dorm": 2}]], 1)["CH2"] == 0


# Global CH override

def test_all_indicators_are_one_for_improvised_or_street():
    for extra in ({"especie": 2}, {"marc_sit_rua_d": 1}, {"marc_sit_rua_p": 1}):
        row = _calcular([[extra]]).row(0, named=True)
        assert all(row[f"CH{i}"] == 1 for i in range(1, 15))
        assert row["CH"] == pytest.approx(1.0)


# CH3 and CH4

def test_ch3_rent_threshold_and_zero_income():
    base = {"renda_pc": 100, "qtd_pessoas": 2}
    assert _fam([[{**base, "aluguel": 61}]], 1)["CH3"] == 1
    assert _fam([[{**base, "aluguel": 60}]], 1)["CH3"] == 0
    assert _fam([[{**base, "renda_pc": 0, "aluguel": 0}]], 1)["CH3"] == 1


def test_ch4_rent_or_zero_income():
    base = {"renda_pc": 100}
    assert _fam([[{**base, "aluguel": 1}]], 1)["CH4"] == 1
    assert _fam([[{**base, "aluguel": 0}]], 1)["CH4"] == 0
    assert _fam([[{**base, "renda_pc": 0, "aluguel": 0}]], 1)["CH4"] == 1


# CH5 and CH6

def test_ch5_requires_precario_floor_and_wall():
    assert _fam([[{"piso": 1, "parede": 5}]], 1)["CH5"] == 1
    assert _fam([[{"piso": 2, "parede": 5}]], 1)["CH5"] == 0
    assert _fam([[{"piso": 1, "parede": 1}]], 1)["CH5"] == 0


def test_ch6_requires_precario_floor_or_wall():
    assert _fam([[{"piso": 1, "parede": 5}]], 1)["CH6"] == 1
    assert _fam([[{"piso": 2, "parede": 5}]], 1)["CH6"] == 1
    assert _fam([[{"piso": 1, "parede": 1}]], 1)["CH6"] == 1
    assert _fam([[{"piso": 2, "parede": 1}]], 1)["CH6"] == 0


# CH7–CH14

def test_ch7_and_ch8_water():
    assert (_fam([[{"agua": 2}]], 1)["CH7"], _fam([[{"agua": 2}]], 1)["CH8"]) == (1, 0)
    assert (_fam([[{"agua": 4}]], 1)["CH7"], _fam([[{"agua": 4}]], 1)["CH8"]) == (1, 1)
    assert _fam([[{"agua": 1}]], 1)["CH7"] == 0


def test_ch9_bathroom():
    assert _fam([[{"banheiro": 2}]], 1)["CH9"] == 1
    assert _fam([[{"banheiro": 1}]], 1)["CH9"] == 0


def test_ch10_sewage():
    assert _fam([[{"banheiro": 1, "esgoto": 3}]], 1)["CH10"] == 1
    assert _fam([[{"banheiro": 1, "esgoto": 1}]], 1)["CH10"] == 0
    assert _fam([[{"banheiro": 2, "esgoto": 3}]], 1)["CH10"] == 0


def test_ch11_and_ch12_waste():
    assert (_fam([[{"lixo": 2}]], 1)["CH11"], _fam([[{"lixo": 2}]], 1)["CH12"]) == (1, 0)
    assert (_fam([[{"lixo": 3}]], 1)["CH11"], _fam([[{"lixo": 3}]], 1)["CH12"]) == (1, 1)
    assert _fam([[{"lixo": 1}]], 1)["CH11"] == 0


def test_ch13_and_ch14_electricity():
    assert (_fam([[{"iluminacao": 3}]], 1)["CH13"], _fam([[{"iluminacao": 3}]], 1)["CH14"]) == (1, 0)
    assert (_fam([[{"iluminacao": 4}]], 1)["CH13"], _fam([[{"iluminacao": 4}]], 1)["CH14"]) == (1, 1)
    assert _fam([[{"iluminacao": 1}]], 1)["CH13"] == 0


def test_ch_index_and_output_schema():
    row = _fam([[{"especie": 2}]], 1)
    assert row["CH"] == pytest.approx(1.0)
    result = _calcular([[{}], [{}]])
    assert result.columns == [COD, *[f"CH{i}" for i in range(1, 15)], "CH"]
    assert result.height == 2
    assert all(result[f"CH{i}"].dtype == pl.Int8 for i in range(1, 15))
    assert result["CH"].dtype == pl.Float64
    assert result["CH"].is_between(0.0, 1.0).all()
