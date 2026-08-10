"""Testes unitários para ``calcular_anos_estudo``.

Variável derivada que implementa o algoritmo de 3 passos da metodologia
IVCAD para determinar os anos completos de estudo de uma pessoa.

Referência fixa: ``2026-05-08``.
"""

import polars as pl

from ivcad.indicadores._comum import (
    ANOS_ESTUDO,
    IDADE,
    calcular_anos_estudo,
    preparar_datas_idade,
)

REF = "2026-05-08"


def _montar(linhas: list[dict]) -> pl.DataFrame:
    """DataFrame sintético com as colunas necessárias."""
    for p in linhas:
        p.setdefault("d.ref_cad", REF)
        p.setdefault("p.ind_frequenta_escola_memb", "1")
        p.setdefault("p.cod_curso_frequenta_memb", None)
        p.setdefault("p.cod_ano_serie_frequenta_memb", None)
        p.setdefault("p.cod_curso_frequentou_pessoa_memb", None)
        p.setdefault("p.cod_ano_serie_frequentou_memb", None)
        p.setdefault("p.cod_sabe_ler_escrever_memb", "1")
    return pl.DataFrame(linhas)


def _calcular(linhas: list[dict]) -> list[int]:
    lf = _montar(linhas).lazy()
    res = lf.pipe(preparar_datas_idade).pipe(calcular_anos_estudo).collect()
    return res[ANOS_ESTUDO].to_list()


# ---------------------------------------------------------------------------
# Passo 1 — zero-out
# ---------------------------------------------------------------------------


def test_passo1_idade_ate_4():
    # Bebê de 2 anos → 0
    assert _calcular([{"d.ref_cad": REF, "p.dta_nasc_pessoa": "2024-05-08"}]) == [0]
    # Criança de 4 anos → 0
    assert _calcular([{"d.ref_cad": REF, "p.dta_nasc_pessoa": "2022-05-08"}]) == [0]
    # Criança de 5 anos → não zero (depende do curso)
    assert _calcular(
        [{"d.ref_cad": REF, "p.dta_nasc_pessoa": "2021-05-08",
          "p.cod_curso_frequenta_memb": "2",
          "p.ind_frequenta_escola_memb": "1"}]
    ) == [0]  # pré-escola → 0 também


def test_passo1_nao_sabe_ler():
    # 12 anos, sabe_ler='2' → 0 (mesmo que esteja frequentando EF)
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2014-05-08",  # 12 anos
                "p.cod_sabe_ler_escrever_memb": "2",
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "5",  # EF 9 anos
                "p.cod_ano_serie_frequenta_memb": "5",  # 5º ano → normalmente 3 anos
            }
        ]
    ) == [0]


# ---------------------------------------------------------------------------
# Passo 2 — frequenta escola atualmente
# ---------------------------------------------------------------------------


def test_passo2_educacao_infantil():
    # Creche, Pré-escola, CA, EJA séries iniciais, Mobral → 0
    for curso in ("1", "2", "3", "9", "12"):
        assert _calcular(
            [
                {
                    "d.ref_cad": REF,
                    "p.dta_nasc_pessoa": "2020-05-08",  # 6 anos
                    "p.ind_frequenta_escola_memb": "1",
                    "p.cod_curso_frequenta_memb": curso,
                    "p.cod_ano_serie_frequenta_memb": "1",
                }
            ]
        ) == [0], f"curso={curso}"


def test_passo2_ef9_anos_1e2():
    # EF 9 anos, 1º e 2º ano → 0
    for ano in ("1", "2"):
        assert _calcular(
            [
                {
                    "d.ref_cad": REF,
                    "p.dta_nasc_pessoa": "2018-05-08",  # 8 anos
                    "p.ind_frequenta_escola_memb": "1",
                    "p.cod_curso_frequenta_memb": "5",
                    "p.cod_ano_serie_frequenta_memb": ano,
                }
            ]
        ) == [0], f"ano={ano}"


def test_passo2_ef8_anos():
    # EF 8 anos, 2º ano → 1
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2016-05-08",  # 10 anos
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "4",
                "p.cod_ano_serie_frequenta_memb": "2",
            }
        ]
    ) == [1]
    # EF 8 anos, 8º ano → 7
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2012-05-08",  # 14 anos
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "4",
                "p.cod_ano_serie_frequenta_memb": "8",
            }
        ]
    ) == [7]


def test_passo2_ef9_anos_avancado():
    # EF 9 anos, 5º ano → 3
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2016-05-08",  # 10 anos
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "5",
                "p.cod_ano_serie_frequenta_memb": "5",
            }
        ]
    ) == [3]
    # EF 9 anos, 9º ano → 7
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2012-05-08",  # 14 anos
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "5",
                "p.cod_ano_serie_frequenta_memb": "9",
            }
        ]
    ) == [7]


def test_passo2_em_regular():
    # EM, 1º ano → 8
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2008-05-08",  # 18 anos
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "7",
                "p.cod_ano_serie_frequenta_memb": "1",
            }
        ]
    ) == [8]
    # EM, 3º ano → 10
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2006-05-08",  # 20 anos
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "7",
                "p.cod_ano_serie_frequenta_memb": "3",
            }
        ]
    ) == [10]


def test_passo2_eja_prev_superior():
    # EM EJA → 8
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1986-05-08",  # 40 anos
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "11",
                "p.cod_ano_serie_frequenta_memb": "1",
            }
        ]
    ) == [8]
    # Pré-vestibular → 11
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2000-05-08",
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "14",
            }
        ]
    ) == [11]
    # Superior → 13
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2000-05-08",
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "13",
            }
        ]
    ) == [13]


# ---------------------------------------------------------------------------
# Passo 3 — NÃO frequenta escola
# ---------------------------------------------------------------------------


def test_passo3_educacao_infantil():
    # Creche, Pré-escola, CA, Mobral, Nenhum → 0
    for curso in ("1", "2", "3", "14", "15"):
        assert _calcular(
            [
                {
                    "d.ref_cad": REF,
                    "p.dta_nasc_pessoa": "1996-05-08",  # 30 anos
                    "p.ind_frequenta_escola_memb": "3",
                    "p.cod_curso_frequentou_pessoa_memb": curso,
                    "p.cod_ano_serie_frequentou_memb": "1",
                }
            ]
        ) == [0], f"curso={curso}"


def test_passo3_ef8_1a4():
    # EF 8 anos 1ª-4ª, 4º ano → 4
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "4",
                "p.cod_ano_serie_frequentou_memb": "4",
            }
        ]
    ) == [4]
    # Não-seriado → 1
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "4",
                "p.cod_ano_serie_frequentou_memb": "10",
            }
        ]
    ) == [1]


def test_passo3_ef8_5a8():
    # EF 8 anos 5ª-8ª, 1º ano (=5º) → 5
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "5",
                "p.cod_ano_serie_frequentou_memb": "1",
            }
        ]
    ) == [5]
    # 8º ano → 8
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "5",
                "p.cod_ano_serie_frequentou_memb": "4",
            }
        ]
    ) == [8]


def test_passo3_ef9():
    # EF 9 anos, 1º ano → 0
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2016-05-08",  # 10 anos
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "6",
                "p.cod_ano_serie_frequentou_memb": "1",
            }
        ]
    ) == [0]
    # EF 9 anos, 6º ano → 5
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2016-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "6",
                "p.cod_ano_serie_frequentou_memb": "6",
            }
        ]
    ) == [5]
    # EF 9 anos, 9º ano → 8
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2016-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "6",
                "p.cod_ano_serie_frequentou_memb": "9",
            }
        ]
    ) == [8]


def test_passo3_em():
    # EM, 1º ano → 9
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "8",
                "p.cod_ano_serie_frequentou_memb": "1",
            }
        ]
    ) == [9]
    # EM, 3º ano → 11
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "8",
                "p.cod_ano_serie_frequentou_memb": "3",
            }
        ]
    ) == [11]
    # EM não-seriado → 11
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "8",
                "p.cod_ano_serie_frequentou_memb": "10",
            }
        ]
    ) == [11]


def test_passo3_eja_superior():
    # EJA EF séries iniciais (10) → 0
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "10",
            }
        ]
    ) == [0]
    # EJA EF séries finais (11) → 8
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "11",
            }
        ]
    ) == [8]
    # EM EJA (12) → 8
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "12",
            }
        ]
    ) == [8]
    # Superior (13) → 14
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "13",
            }
        ]
    ) == [14]


def test_catch_all_default_zero():
    # Adulto sem nenhuma informação → 0
    assert _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",
                "p.ind_frequenta_escola_memb": "3",
                # todos os cursos/anos = None → otherwise → 0
            }
        ]
    ) == [0]


def test_multiplas_pessoas():
    # Duas pessoas com valores diferentes
    res = _calcular(
        [
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "2020-05-08",  # 6 anos
                "p.ind_frequenta_escola_memb": "1",
                "p.cod_curso_frequenta_memb": "5",  # EF 9 anos
                "p.cod_ano_serie_frequenta_memb": "1",  # 1º → 0
            },
            {
                "d.ref_cad": REF,
                "p.dta_nasc_pessoa": "1996-05-08",  # 30 anos
                "p.ind_frequenta_escola_memb": "3",
                "p.cod_curso_frequentou_pessoa_memb": "8",  # EM
                "p.cod_ano_serie_frequentou_memb": "3",     # 3º → 11
            },
        ]
    )
    assert res == [0, 11]
