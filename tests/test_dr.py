"""Testes da dimensão DR — Disponibilidade de Recursos (DR1–DR3).

Referência fixa: ``2026-05-08``.
Linha de pobreza: R$ 218.00 per capita.
"""

import polars as pl
import pytest

from ivcad.indicadores import dr

COD = "d.cod_familiar_fam"


def _montar(familias: list[list[dict]]) -> pl.DataFrame:
    """Constrói um DataFrame a partir de listas de famílias.

    Cada pessoa é um dict com: ``renda_media`` (string ou float),
    ``renda_total``, ``marc_pbf`` (0 ou 1), ``nis`` (string).
    As colunas ``d.*`` se repetem para todos os membros da mesma família.
    """
    linhas = []
    for i, familia in enumerate(familias, start=1):
        cod = f"F{i:06d}"
        for p in familia:
            linhas.append(
                {
                    COD: cod,
                    "d.vlr_renda_media_fam": str(p.get("renda_media", "0")),
                    "d.vlr_renda_total_fam": str(p.get("renda_total", "0")),
                    "d.marc_pbf": str(p.get("marc_pbf", 0)),
                    "p.num_nis_pessoa_atual": str(p.get("nis", "")),
                }
            )
    return pl.DataFrame(linhas)


def _calcular(
    familias: list[list[dict]],
    pbf_data: list[dict] | None = None,
    bpc_data: list[dict] | None = None,
) -> pl.DataFrame:
    df = _montar(familias)
    pbf_lf = None
    if pbf_data is not None:
        pbf_lf = pl.DataFrame(pbf_data).lazy()
    bpc_lf = None
    if bpc_data is not None:
        bpc_lf = pl.DataFrame(bpc_data).lazy()
    return dr.calcular(df, pbf_lf=pbf_lf, bpc_lf=bpc_lf)


def _fam(
    familias: list[list[dict]],
    indice: int,
    pbf_data: list[dict] | None = None,
    bpc_data: list[dict] | None = None,
) -> dict:
    cod = f"F{indice:06d}"
    row = _calcular(familias, pbf_data, bpc_data).filter(pl.col(COD) == cod)
    assert row.height == 1, f"Família {cod} não encontrada ou duplicada"
    return row.to_dicts()[0]


# ---------------------------------------------------------------------------
# DR1 — sem PBF e sem renda total
# ---------------------------------------------------------------------------


def test_dr1_sem_pbf_e_sem_renda():
    # marc_pbf=0, renda_total=0 → DR1 = 1
    fam = [{"marc_pbf": 0, "renda_total": 0}]
    assert _fam([fam], 1)["DR1"] == 1


def test_dr1_com_pbf():
    # marc_pbf=1 → DR1 = 0 (tem PBF)
    fam = [{"marc_pbf": 1, "renda_total": 0}]
    assert _fam([fam], 1)["DR1"] == 0


def test_dr1_com_renda():
    # marc_pbf=0 mas renda_total=500 → DR1 = 0
    fam = [{"marc_pbf": 0, "renda_total": 500}]
    assert _fam([fam], 1)["DR1"] == 0


def test_dr1_familia_multipessoal():
    # 3 membros, todos com os mesmos dados → DR1 = 1
    fam = [
        {"marc_pbf": 0, "renda_total": 0},
        {"marc_pbf": 0, "renda_total": 0},
        {"marc_pbf": 0, "renda_total": 0},
    ]
    assert _fam([fam], 1)["DR1"] == 1


# ---------------------------------------------------------------------------
# DR2 — pobreza mesmo com PBF
# ---------------------------------------------------------------------------


def test_dr2_pobreza_mesmo_com_pbf():
    # Família: 2 membros, 1 recebe PBF R$ 200.
    # renda_media = 100 → total sem PBF = 100 * 2 = 200
    # pbf_per_capita = 200 / 2 = 100
    # total_com_pbf = 100 + 100 = 200 ≤ 218 → DR2 = 1
    fam = [
        {"renda_media": 100, "renda_total": 200, "nis": "111"},
        {"renda_media": 100, "renda_total": 200, "nis": "222"},
    ]
    pbf = [
        {"_nis": "111", "_pbf_valor": 200.0},
    ]
    assert _fam([fam], 1, pbf)["DR2"] == 1


def test_dr2_nao_pobre_com_pbf():
    # Família: 2 membros, 1 recebe PBF R$ 600.
    # renda_media = 200 → total sem PBF = 400
    # pbf_per_capita = 600/2 = 300
    # total = 300 + 200 = 500 > 218 → DR2 = 0
    fam = [
        {"renda_media": 200, "renda_total": 400, "nis": "111"},
        {"renda_media": 200, "renda_total": 400, "nis": "222"},
    ]
    pbf = [
        {"_nis": "111", "_pbf_valor": 600.0},
    ]
    assert _fam([fam], 1, pbf)["DR2"] == 0


def test_dr2_sem_pbf():
    # Família sem ninguém no PBF → pbf_total=0
    # renda_media = 100 → total = 0 + 100 = 100 ≤ 218 → DR2 = 1
    fam = [
        {"renda_media": 100, "renda_total": 200, "nis": "111"},
    ]
    assert _fam([fam], 1)["DR2"] == 1


def test_dr2_dois_membros_recebem_pbf():
    # 3 membros, 2 recebem PBF (200 e 400)
    # renda_media = 50
    # pbf_per_capita = (200+400)/3 = 200
    # total = 200 + 50 = 250 > 218 → DR2 = 0
    fam = [
        {"renda_media": 50, "renda_total": 150, "nis": "111"},
        {"renda_media": 50, "renda_total": 150, "nis": "222"},
        {"renda_media": 50, "renda_total": 150, "nis": "333"},
    ]
    pbf = [
        {"_nis": "111", "_pbf_valor": 200.0},
        {"_nis": "222", "_pbf_valor": 400.0},
    ]
    assert _fam([fam], 1, pbf)["DR2"] == 0


# ---------------------------------------------------------------------------
# DR3 — pobreza sem PBF (renda_media ≤ 218)
# ---------------------------------------------------------------------------


def test_dr3_renda_media_abaixo_218():
    fam = [{"renda_media": 100}]
    assert _fam([fam], 1)["DR3"] == 1


def test_dr3_renda_media_igual_218():
    fam = [{"renda_media": 218}]
    assert _fam([fam], 1)["DR3"] == 1


def test_dr3_renda_media_acima_218():
    fam = [{"renda_media": 500}]
    assert _fam([fam], 1)["DR3"] == 0


def test_dr3_zero():
    fam = [{"renda_media": 0}]
    assert _fam([fam], 1)["DR3"] == 1


# ---------------------------------------------------------------------------
# DR4 — pobreza se não considerar PBF e BPC (renda_media - bpc_per_capita ≤ 218)
# ---------------------------------------------------------------------------


def test_dr4_nao_pobre_sem_bpc():
    # Família 3 membros, 1 recebe BPC R$ 1.621.
    # bpc_per_capita = 1621/3 = 540.33
    # renda_media = 1000 → 1000 - 540.33 = 459.67 > 218 → DR4 = 0
    fam = [
        {"renda_media": 1000, "renda_total": 3000, "nis": "111"},
        {"renda_media": 1000, "renda_total": 3000, "nis": "222"},
        {"renda_media": 1000, "renda_total": 3000, "nis": "333"},
    ]
    bpc = [{"_nis": "111", "_bpc_valor": 1621.0}]
    assert _fam([fam], 1, bpc_data=bpc)["DR4"] == 0


def test_dr4_pobre_dependente_do_bpc():
    # Mesma família, mas renda_media = 100:
    # 100 - 540.33 = -440.33 ≤ 218 → DR4 = 1
    fam = [
        {"renda_media": 100, "renda_total": 300, "nis": "111"},
        {"renda_media": 100, "renda_total": 300, "nis": "222"},
        {"renda_media": 100, "renda_total": 300, "nis": "333"},
    ]
    bpc = [{"_nis": "111", "_bpc_valor": 1621.0}]
    assert _fam([fam], 1, bpc_data=bpc)["DR4"] == 1


def test_dr4_sem_bpc_equivale_a_dr3():
    # Sem BPC → _bpc_valor=0 → DR4 = (renda_media ≤ 218) = DR3
    fam = [{"renda_media": 500}]
    res = _fam([fam], 1)
    assert res["DR4"] == res["DR3"] == 0

    fam_pobre = [{"renda_media": 100}]
    res = _fam([fam_pobre], 1)
    assert res["DR4"] == res["DR3"] == 1


def test_dr4_bpc_em_mais_de_um_membro():
    # 4 membros, 2 recebem BPC (1621 e 1621)
    # bpc_per_capita = 3242/4 = 810.50
    # renda_media = 1500 → 1500 - 810.50 = 689.50 > 218 → DR4 = 0
    fam = [
        {"renda_media": 1500, "renda_total": 6000, "nis": "111"},
        {"renda_media": 1500, "renda_total": 6000, "nis": "222"},
        {"renda_media": 1500, "renda_total": 6000, "nis": "333"},
        {"renda_media": 1500, "renda_total": 6000, "nis": "444"},
    ]
    bpc = [
        {"_nis": "111", "_bpc_valor": 1621.0},
        {"_nis": "222", "_bpc_valor": 1621.0},
    ]
    assert _fam([fam], 1, bpc_data=bpc)["DR4"] == 0


# ---------------------------------------------------------------------------
# Índice DR
# ---------------------------------------------------------------------------


def test_indice_dr_todos_um():
    # Família sem PBF, sem renda (DR1=1), sem PBF (DR2=1 pois renda 0 ≤ 218),
    # renda_media 0 (DR3=1), sem BPC (DR4=1) → DR = 1.0
    fam = [{"marc_pbf": 0, "renda_total": 0, "renda_media": 0}]
    resultado = _fam([fam], 1)
    for c in ["DR1", "DR2", "DR3", "DR4"]:
        assert resultado[c] == 1, f"{c} deveria ser 1"
    assert resultado["DR"] == pytest.approx(1.0)


def test_indice_dr_todos_zero():
    # Família com renda_media alta (500), sem PBF recebido, sem BPC:
    # DR1=0 (tem renda), DR2=0 (500 > 218), DR3=0, DR4=0 → DR = 0.0
    fam = [{"marc_pbf": 0, "renda_total": 1500, "renda_media": 500}]
    resultado = _fam([fam], 1)
    assert resultado["DR"] == 0.0


def test_indice_dr_parcial():
    # Família com renda_media = 100 (DR3=1, DR4=1 se sem BPC), marc_pbf=1
    # → DR1=0 (tem PBF), DR2=1 (100+0 ≤ 218) → DR = 3/4
    fam = [{"marc_pbf": 1, "renda_total": 300, "renda_media": 100}]
    resultado = _fam([fam], 1)
    assert resultado["DR"] == pytest.approx(3 / 4)


# ---------------------------------------------------------------------------
# Estrutura de saída
# ---------------------------------------------------------------------------


def test_saida_colunas_e_uma_linha_por_familia():
    fams = [
        [{"marc_pbf": 0, "renda_total": 0, "renda_media": 0}],
        [{"marc_pbf": 1, "renda_total": 500, "renda_media": 250}],
    ]
    resultado = _calcular(fams)
    assert resultado.columns == [COD, "DR1", "DR2", "DR3", "DR4", "DR"]
    assert resultado.height == 2
    assert all(resultado[c].dtype == pl.Int8 for c in ["DR1", "DR2", "DR3", "DR4"])
    assert resultado["DR"].dtype == pl.Float64
    assert resultado["DR"].is_between(0.0, 1.0).all()
