"""Testes da dimensão NC — Necessidade de Cuidados.

Os testes usam DataFrames sintéticos com a data de referência fixa
``2026-05-08``, de modo que as idades são conhecidas exatamente:

    nascimento 2026-05-08 → 0 anos     nascimento 2008-05-08 → 18 anos
    nascimento 2023-05-08 → 3 anos     nascimento 1967-05-08 → 59 anos
    nascimento 2022-05-08 → 4 anos     nascimento 1966-05-08 → 60 anos
    nascimento 2020-05-08 → 6 anos     nascimento 2014-05-08 → 12 anos
    nascimento 2019-05-08 → 7 anos     nascimento 2013-05-08 → 13 anos
"""

import polars as pl
import pytest

from ivcad.indicadores import nc

REF = "2026-05-08"

COD = "d.cod_familiar_fam"


def _montar(familias: list[list[dict]]) -> pl.DataFrame:
    """Constrói um DataFrame de pessoas a partir de listas de famílias.

    Cada família é uma lista de pessoas; cada pessoa é um dict com as chaves
    ``nasc`` (YYYY-MM-DD), ``sexo`` (1 ou 2) e ``defic`` (1 ou 2).
    """
    linhas = []
    for i, familia in enumerate(familias, start=1):
        for p in familia:
            linhas.append(
                {
                    COD: f"F{i:06d}",
                    "d.ref_cad": REF,
                    "p.dta_nasc_pessoa": p["nasc"],
                    "p.cod_sexo_pessoa": str(p["sexo"]),
                    "p.cod_deficiencia_memb": str(p["defic"]),
                }
            )
    return pl.DataFrame(linhas)


def _calcular(familias: list[list[dict]]) -> pl.DataFrame:
    return nc.calcular(_montar(familias))


def _fam(familias: list[list[dict]], indice: int) -> dict:
    """Retorna a linha (dict) do resultado para a família de índice 1-based."""
    cod = f"F{indice:06d}"
    row = _calcular(familias).filter(pl.col(COD) == cod)
    assert row.height == 1, f"Família {cod} não encontrada ou duplicada"
    return row.to_dicts()[0]


# ---------------------------------------------------------------------------
# IDADE (via NC1: criança de 0 a 3 anos)
# ---------------------------------------------------------------------------


def test_idade_anos_completos_nao_completou_aniversario():
    # Mesma pessoa (nascida em 2022-05-09) com referências em dias diferentes:
    # ref 2026-05-08 → 3 anos completos (ainda não fez 4) → NC1 = 1
    # ref 2026-05-09 → 4 anos completos (fez aniversário) → NC1 = 0
    linhas = [
        {
            COD: "F000001",
            "d.ref_cad": "2026-05-08",
            "p.dta_nasc_pessoa": "2022-05-09",
            "p.cod_sexo_pessoa": "1",
            "p.cod_deficiencia_memb": "2",
        },
        {
            COD: "F000002",
            "d.ref_cad": "2026-05-09",
            "p.dta_nasc_pessoa": "2022-05-09",
            "p.cod_sexo_pessoa": "1",
            "p.cod_deficiencia_memb": "2",
        },
    ]
    resultado = nc.calcular(pl.DataFrame(linhas))
    nc1 = resultado.select(COD, "NC1").to_dict(as_series=False)
    assert nc1[COD] == ["F000001", "F000002"]
    assert nc1["NC1"] == [1, 0]


def test_nc1_bordas():
    # 0 anos → NC1 = 1
    assert _fam([[{"nasc": "2026-05-08", "sexo": 1, "defic": 2}]], 1)["NC1"] == 1
    # 3 anos → NC1 = 1
    assert _fam([[{"nasc": "2023-05-08", "sexo": 1, "defic": 2}]], 1)["NC1"] == 1
    # 4 anos → NC1 = 0
    assert _fam([[{"nasc": "2022-05-08", "sexo": 1, "defic": 2}]], 1)["NC1"] == 0


def test_nc2_bordas():
    # 6 anos → NC2 = 1
    assert _fam([[{"nasc": "2020-05-08", "sexo": 1, "defic": 2}]], 1)["NC2"] == 1
    # 7 anos → NC2 = 0 (mas NC3 = 1)
    fam = [{"nasc": "2019-05-08", "sexo": 1, "defic": 2}]
    assert _fam([fam], 1)["NC2"] == 0
    assert _fam([fam], 1)["NC3"] == 1


def test_nc3_bordas():
    # 12 anos → NC3 = 1
    assert _fam([[{"nasc": "2014-05-08", "sexo": 1, "defic": 2}]], 1)["NC3"] == 1
    # 13 anos → NC3 = 0
    assert _fam([[{"nasc": "2013-05-08", "sexo": 1, "defic": 2}]], 1)["NC3"] == 0


def test_nc3_detecta_crianca_em_familia_multipessoal():
    # Família de 3 com 1 criança de 5 anos → NC3 = 1
    fam = [
        {"nasc": "1980-01-01", "sexo": 1, "defic": 2},
        {"nasc": "1982-01-01", "sexo": 2, "defic": 2},
        {"nasc": "2021-05-08", "sexo": 1, "defic": 2},  # 5 anos
    ]
    assert _fam([fam], 1)["NC3"] == 1


# ---------------------------------------------------------------------------
# NC4 — deficiência
# ---------------------------------------------------------------------------


def test_nc4_presenca_deficiencia():
    # Sem deficiência → 0
    assert _fam([[{"nasc": "1980-01-01", "sexo": 1, "defic": 2}]], 1)["NC4"] == 0
    # Com deficiência → 1
    assert _fam([[{"nasc": "1980-01-01", "sexo": 1, "defic": 1}]], 1)["NC4"] == 1
    # Família multipessoal com um deficiente → 1
    fam = [
        {"nasc": "1980-01-01", "sexo": 1, "defic": 2},
        {"nasc": "1982-01-01", "sexo": 2, "defic": 1},
    ]
    assert _fam([fam], 1)["NC4"] == 1


# ---------------------------------------------------------------------------
# NC5 — idoso de 60 anos ou mais
# ---------------------------------------------------------------------------


def test_nc5_bordas():
    # 59 anos → NC5 = 0
    assert _fam([[{"nasc": "1967-05-08", "sexo": 1, "defic": 2}]], 1)["NC5"] == 0
    # 60 anos → NC5 = 1
    assert _fam([[{"nasc": "1966-05-08", "sexo": 1, "defic": 2}]], 1)["NC5"] == 1


# ---------------------------------------------------------------------------
# NC6 — metade ou menos dos membros em idade adulta (18 a 59)
# ---------------------------------------------------------------------------


def test_nc6_razao_igual_a_0_5():
    # 2 adultos em família de 4 → 0.5 → NC6 = 1
    fam = [
        {"nasc": "2008-05-08", "sexo": 1, "defic": 2},  # 18
        {"nasc": "2000-05-08", "sexo": 2, "defic": 2},  # 26
        {"nasc": "2016-05-08", "sexo": 1, "defic": 2},  # 10
        {"nasc": "2020-05-08", "sexo": 2, "defic": 2},  # 6
    ]
    assert _fam([fam], 1)["NC6"] == 1


def test_nc6_razao_acima_de_0_5():
    # 3 adultos em família de 4 → 0.75 → NC6 = 0
    fam = [
        {"nasc": "2008-05-08", "sexo": 1, "defic": 2},  # 18
        {"nasc": "2000-05-08", "sexo": 2, "defic": 2},  # 26
        {"nasc": "1990-05-08", "sexo": 1, "defic": 2},  # 36
        {"nasc": "2020-05-08", "sexo": 2, "defic": 2},  # 6
    ]
    assert _fam([fam], 1)["NC6"] == 0


def test_nc6_sem_adultos():
    # Só crianças → razão 0.0 → NC6 = 1
    fam = [
        {"nasc": "2016-05-08", "sexo": 1, "defic": 2},  # 10
        {"nasc": "2020-05-08", "sexo": 2, "defic": 2},  # 6
    ]
    assert _fam([fam], 1)["NC6"] == 1


# ---------------------------------------------------------------------------
# NC7 — condição composta (criança/idoso/deficiente + razão de mulheres adultas)
# ---------------------------------------------------------------------------


def test_nc7_crianca_e_razao_fem_adulta_baixa():
    # 1 criança (5) + 1 homem adulto → 0 mulheres adultas → razão 0.0 → NC7 = 1
    fam = [
        {"nasc": "2000-05-08", "sexo": 1, "defic": 2},  # 26, homem
        {"nasc": "2021-05-08", "sexo": 1, "defic": 2},  # 5, criança
    ]
    assert _fam([fam], 1)["NC7"] == 1


def test_nc7_crianca_mas_razao_fem_adulta_acima_de_0_5():
    # 1 criança + 3 mulheres adultas (família de 4) → razão 0.75 → NC7 = 0
    fam = [
        {"nasc": "2000-05-08", "sexo": 2, "defic": 2},  # 26, mulher
        {"nasc": "1998-05-08", "sexo": 2, "defic": 2},  # 28, mulher
        {"nasc": "1990-05-08", "sexo": 2, "defic": 2},  # 36, mulher
        {"nasc": "2021-05-08", "sexo": 1, "defic": 2},  # 5, criança
    ]
    assert _fam([fam], 1)["NC7"] == 0


def test_nc7_sem_crianca_idoso_ou_deficiente():
    # Sem pré-condição (nem criança, idoso ou deficiente) → NC7 = 0,
    # mesmo com razão de mulheres adultas baixa
    fam = [
        {"nasc": "2000-05-08", "sexo": 1, "defic": 2},  # 26, homem
        {"nasc": "1998-05-08", "sexo": 1, "defic": 2},  # 28, homem
    ]
    assert _fam([fam], 1)["NC7"] == 0


def test_nc7_idoso_com_razao_fem_adulta_0_5():
    # 1 idoso (70) + 1 mulher adulta + 2 crianças → razão 0.25 → NC7 = 1
    fam = [
        {"nasc": "1956-05-08", "sexo": 1, "defic": 2},  # 70, idoso
        {"nasc": "1990-05-08", "sexo": 2, "defic": 2},  # 36, mulher adulta
        {"nasc": "2016-05-08", "sexo": 1, "defic": 2},  # 10, criança
        {"nasc": "2020-05-08", "sexo": 2, "defic": 2},  # 6, criança
    ]
    assert _fam([fam], 1)["NC7"] == 1


def test_nc7_deficiente_com_razao_fem_adulta_baixa():
    # 1 deficiente (homem, 30) + 1 mulher adulta + 1 criança → razão 1/3 → NC7 = 1
    fam = [
        {"nasc": "1996-05-08", "sexo": 1, "defic": 1},  # 30, deficiente
        {"nasc": "1992-05-08", "sexo": 2, "defic": 2},  # 34, mulher adulta
        {"nasc": "2021-05-08", "sexo": 1, "defic": 2},  # 5, criança
    ]
    assert _fam([fam], 1)["NC7"] == 1


# ---------------------------------------------------------------------------
# Índice NC
# ---------------------------------------------------------------------------


def test_indice_nc_todos_um():
    # Família: 1 criança de 3 anos (NC1,NC2,NC3=1), 1 idosa de 76 (NC5=1),
    # sem adultos 18-59 (NC6=1), sem mulher adulta 18-59 (NC7=1). NC4=0.
    # → NC = 6/7
    fam = [
        {"nasc": "2023-05-08", "sexo": 1, "defic": 2},  # 3, criança
        {"nasc": "1950-05-08", "sexo": 2, "defic": 2},  # 76, idosa
    ]
    resultado = _fam([fam], 1)
    assert resultado["NC"] == pytest.approx(6 / 7)


def test_indice_nc_todos_zero():
    # Adulto homem de 30 sem deficiência: nenhum indicador ativo → NC = 0.0
    fam = [{"nasc": "1996-05-08", "sexo": 1, "defic": 2}]
    assert _fam([fam], 1)["NC"] == 0.0


def test_indice_nc_idoso_solitario():
    # Idoso de 70 sozinho: NC5=1 (60+), NC6=1 (0 adultos 18-59 de 1 membro),
    # NC7=1 (idoso presente e 0 mulheres adultas). → NC = 3/7
    fam = [{"nasc": "1956-05-08", "sexo": 1, "defic": 2}]
    resultado = _fam([fam], 1)
    assert resultado["NC"] == pytest.approx(3 / 7)


# ---------------------------------------------------------------------------
# Estrutura de saída
# ---------------------------------------------------------------------------


def test_saida_colunas_e_uma_linha_por_familia():
    fams = [
        [{"nasc": "2021-05-08", "sexo": 1, "defic": 2}],
        [{"nasc": "1996-05-08", "sexo": 2, "defic": 2}],
    ]
    resultado = _calcular(fams)
    assert resultado.columns == [COD, "NC1", "NC2", "NC3", "NC4", "NC5", "NC6", "NC7", "NC"]
    assert resultado.height == 2
    assert all(resultado[c].dtype == pl.Int8 for c in ["NC1", "NC2", "NC3", "NC4", "NC5", "NC6", "NC7"])
    assert resultado["NC"].dtype == pl.Float64
    assert resultado["NC"].is_between(0.0, 1.0).all()
