"""Testes da dimensão DCA — Desenvolvimento de Crianças e Adolescentes (DCA1–DCA4).

Os testes usam DataFrames sintéticos com a data de referência fixa
``2026-05-08``, de modo que as idades são conhecidas exatamente:

    nascimento 2026-05-08 → 0 anos     nascimento 2013-05-08 → 13 anos
    nascimento 2017-05-08 → 9 anos     nascimento 2012-05-08 → 14 anos
    nascimento 2016-05-08 → 10 anos    nascimento 2011-05-08 → 15 anos
    nascimento 2014-05-08 → 12 anos    nascimento 2009-05-08 → 17 anos
    nascimento 2008-05-08 → 18 anos    nascimento 2010-05-08 → 16 anos

Códigos usados (string):
- ``p.ind_trabalho_infantil_pessoa``: 1 = Sim, 2 = Não
- ``p.cod_trabalhou_memb``: 1 = Sim, 2 = Não
- ``p.cod_afastado_trab_memb``: 1 = Sim, 2 = Não
- ``p.cod_principal_trab_memb``: 10 = Estagiário, 11 = Aprendiz
- ``p.cod_sabe_ler_escrever_memb``: 1 = Sim, 2 = Não
- ``p.ind_frequenta_escola_memb``: 3/4 = fora da escola, 1/2 = frequenta
"""

import polars as pl
import pytest

from ivcad.indicadores import dca

REF = "2026-05-08"

COD = "d.cod_familiar_fam"


def _montar(familias: list[list[dict]]) -> pl.DataFrame:
    """Constrói um DataFrame de pessoas a partir de listas de famílias.

    Cada família é uma lista de pessoas; cada pessoa é um dict com as chaves:
    ``nasc`` (YYYY-MM-DD), ``frequenta`` (1-4), ``trab_infantil`` (1-2),
    ``trabalhou`` (1-2), ``afastado`` (1-2), ``principal`` (1-11),
    ``sabe_ler`` (1-2).
    """
    linhas = []
    for i, familia in enumerate(familias, start=1):
        for p in familia:
            linhas.append(
                {
                    COD: f"F{i:06d}",
                    "d.ref_cad": REF,
                    "p.dta_nasc_pessoa": p["nasc"],
                    "p.ind_frequenta_escola_memb": str(p.get("frequenta", 1)),
                    "p.cod_curso_frequenta_memb": str(v) if (v := p.get("curso_freq")) is not None else None,
                    "p.cod_ano_serie_frequenta_memb": str(v) if (v := p.get("ano_serie_freq")) is not None else None,
                    "p.cod_curso_frequentou_pessoa_memb": str(v) if (v := p.get("curso_freqtou")) is not None else None,
                    "p.cod_ano_serie_frequentou_memb": str(v) if (v := p.get("ano_serie_freqtou")) is not None else None,
                    "p.ind_trabalho_infantil_pessoa": str(p.get("trab_infantil", 2)),
                    "p.cod_trabalhou_memb": str(p.get("trabalhou", 2)),
                    "p.cod_afastado_trab_memb": str(p.get("afastado", 2)),
                    "p.cod_principal_trab_memb": str(p.get("principal", 1)),
                    "p.cod_sabe_ler_escrever_memb": str(p.get("sabe_ler", 1)),
                }
            )
    return pl.DataFrame(linhas)


def _calcular(familias: list[list[dict]]) -> pl.DataFrame:
    return dca.calcular(_montar(familias))


def _fam(familias: list[list[dict]], indice: int) -> dict:
    """Retorna a linha (dict) do resultado para a família de índice 1-based."""
    cod = f"F{indice:06d}"
    row = _calcular(familias).filter(pl.col(COD) == cod)
    assert row.height == 1, f"Família {cod} não encontrada ou duplicada"
    return row.to_dicts()[0]


# ---------------------------------------------------------------------------
# DCA1 — menor de 16 anos trabalhando (sem estágio/aprendiz)
# ---------------------------------------------------------------------------


def test_dca1_marcacao_trabalho_infantil():
    # Marcação = 1 com criança < 16 → DCA1 = 1 (condição a)
    for idade in (7, 9, 10, 13, 14, 15):
        nasc = f"{2026 - idade:04d}-05-08"
        fam = [{"nasc": nasc, "trab_infantil": 1}]
        assert _fam([fam], 1)["DCA1"] == 1, f"idade {idade}"


def test_dca1_marcacao_em_maior_de_16():
    # 16 anos com marcação → DCA1 = 0 (fora da regra "menor de 16")
    fam = [{"nasc": "2010-05-08", "trab_infantil": 1}]  # 16 anos
    assert _fam([fam], 1)["DCA1"] == 0


def test_dca1_10_a_13_trabalhou_ou_afastado():
    # 10-13 que trabalhou (trabalhou=1) → 1 (condição b)
    fam = [{"nasc": "2014-05-08", "trabalhou": 1}]  # 12 anos
    assert _fam([fam], 1)["DCA1"] == 1
    # 10-13 afastado (trabalhou=2, afastado=1) → 1
    fam = [{"nasc": "2016-05-08", "trabalhou": 2, "afastado": 1}]  # 10 anos
    assert _fam([fam], 1)["DCA1"] == 1


def test_dca1_10_a_13_nao_trabalhou():
    # 10-13 que não trabalhou nem esteve afastado → 0
    fam = [{"nasc": "2014-05-08", "trabalhou": 2, "afastado": 2}]  # 12 anos
    assert _fam([fam], 1)["DCA1"] == 0


def test_dca1_9_anos_trabalhou():
    # 9 anos (fora da faixa 10-13) que trabalhou, sem marcação → 0
    fam = [{"nasc": "2017-05-08", "trabalhou": 1}]  # 9 anos
    assert _fam([fam], 1)["DCA1"] == 0


def test_dca1_14_15_estagiario_ou_aprendiz():
    # 14-15 trabalhando como estagiário (10) ou aprendiz (11) → 0 (condição c exclui)
    for principal in (10, 11):
        fam = [{"nasc": "2012-05-08", "trabalhou": 1, "principal": principal}]  # 14 anos
        assert _fam([fam], 1)["DCA1"] == 0, f"principal {principal}"


def test_dca1_14_15_outra_funcao():
    # 14-15 trabalhando em outra função (ex.: 3 = empregado sem carteira) → 1
    for principal in (1, 3, 9):
        fam = [{"nasc": "2011-05-08", "trabalhou": 1, "principal": principal}]  # 15 anos
        assert _fam([fam], 1)["DCA1"] == 1, f"principal {principal}"


def test_dca1_14_15_afastado_nao_estagiario():
    # 14-15 afastado com função não estagiário/aprendiz → 1
    fam = [{"nasc": "2012-05-08", "trabalhou": 2, "afastado": 1, "principal": 3}]
    assert _fam([fam], 1)["DCA1"] == 1


def test_dca1_borda_16_anos_trabalhou():
    # 16 anos trabalhando (sem marcação) → 0 (não é menor de 16)
    fam = [{"nasc": "2010-05-08", "trabalhou": 1, "principal": 3}]  # 16 anos
    assert _fam([fam], 1)["DCA1"] == 0


# ---------------------------------------------------------------------------
# DCA2 — adolescente de 15 a 17 anos fora da escola
# ---------------------------------------------------------------------------


def test_dca2_15_17_fora_da_escola():
    for frequenta in ("3", "4"):
        fam = [{"nasc": "2011-05-08", "frequenta": frequenta}]  # 15 anos
        assert _fam([fam], 1)["DCA2"] == 1


def test_dca2_bordas_idade():
    # 14 anos fora da escola → DCA2 = 0
    fam14 = [{"nasc": "2012-05-08", "frequenta": 3}]
    assert _fam([fam14], 1)["DCA2"] == 0
    # 15 anos fora da escola → 1
    fam15 = [{"nasc": "2011-05-08", "frequenta": 3}]
    assert _fam([fam15], 1)["DCA2"] == 1
    # 17 anos fora da escola → 1
    fam17 = [{"nasc": "2009-05-08", "frequenta": 3}]
    assert _fam([fam17], 1)["DCA2"] == 1
    # 18 anos fora da escola → 0
    fam18 = [{"nasc": "2008-05-08", "frequenta": 3}]
    assert _fam([fam18], 1)["DCA2"] == 0


def test_dca2_frequenta_escola():
    fam = [{"nasc": "2011-05-08", "frequenta": 1}]  # 15 anos, frequenta
    assert _fam([fam], 1)["DCA2"] == 0


# ---------------------------------------------------------------------------
# DCA3 — criança ou adolescente de 7 a 17 anos fora da escola
# ---------------------------------------------------------------------------


def test_dca3_7_17_fora_da_escola():
    for idade in (7, 12, 17):
        nasc = f"{2026 - idade:04d}-05-08"
        fam = [{"nasc": nasc, "frequenta": 4}]
        assert _fam([fam], 1)["DCA3"] == 1, f"idade {idade}"


def test_dca3_bordas_idade():
    # 6 anos fora da escola → DCA3 = 0
    fam6 = [{"nasc": "2020-05-08", "frequenta": 3}]
    assert _fam([fam6], 1)["DCA3"] == 0
    # 7 anos fora da escola → 1
    fam7 = [{"nasc": "2019-05-08", "frequenta": 3}]
    assert _fam([fam7], 1)["DCA3"] == 1
    # 18 anos fora da escola → 0
    fam18 = [{"nasc": "2008-05-08", "frequenta": 3}]
    assert _fam([fam18], 1)["DCA3"] == 0


def test_dca3_frequenta_escola():
    fam = [{"nasc": "2015-05-08", "frequenta": 1}]  # 11 anos, frequenta
    assert _fam([fam], 1)["DCA3"] == 0


# ---------------------------------------------------------------------------
# DCA4 — criança ou adolescente de 10 a 17 anos analfabeto
# ---------------------------------------------------------------------------


def test_dca4_nao_sabe_ler_escrever():
    for idade in (10, 14, 17):
        nasc = f"{2026 - idade:04d}-05-08"
        fam = [{"nasc": nasc, "sabe_ler": 2}]
        assert _fam([fam], 1)["DCA4"] == 1, f"idade {idade}"


def test_dca4_sabe_ler():
    fam = [{"nasc": "2014-05-08", "sabe_ler": 1}]  # 12 anos, sabe ler
    assert _fam([fam], 1)["DCA4"] == 0


def test_dca4_bordas_idade():
    # 9 anos analfabeto → DCA4 = 0
    fam9 = [{"nasc": "2017-05-08", "sabe_ler": 2}]
    assert _fam([fam9], 1)["DCA4"] == 0
    # 10 anos analfabeto → 1
    fam10 = [{"nasc": "2016-05-08", "sabe_ler": 2}]
    assert _fam([fam10], 1)["DCA4"] == 1
    # 18 anos analfabeto → 0
    fam18 = [{"nasc": "2008-05-08", "sabe_ler": 2}]
    assert _fam([fam18], 1)["DCA4"] == 0


# ---------------------------------------------------------------------------
# DCA5 — defasagem idade-série superior a 2 anos
# ---------------------------------------------------------------------------


def test_dca5_defasagem_presente():
    # Criança de 12 anos, só tem 2 anos de estudo:
    # IDADE - (7 + ANOS_ESTUDO) = 12 - (7 + 2) = 3 > 2 → DCA5 = 1
    # Para ter 2 anos de estudo: EF 9 anos, 4º ano (3→1, 4→2)
    fam = [
        {
            "nasc": "2014-05-08",  # 12 anos
            "frequenta": 1,
            "curso_freq": 5,   # EF 9 anos
            "ano_serie_freq": 4,  # 4º ano → 2 anos de estudo
        }
    ]
    assert _fam([fam], 1)["DCA5"] == 1


def test_dca5_defasagem_ausente():
    # Criança de 12 anos com 5 anos de estudo:
    # 12 - (7 + 5) = 0 ≤ 2 → DCA5 = 0
    # 5 anos de estudo: EF 9 anos, 7º ano (3→1, 4→2, 5→3, 6→4, 7→5)
    fam = [
        {
            "nasc": "2014-05-08",  # 12 anos
            "frequenta": 1,
            "curso_freq": 5,
            "ano_serie_freq": 7,  # 7º → 5 anos
        }
    ]
    assert _fam([fam], 1)["DCA5"] == 0


def test_dca5_bordas_idade():
    # 9 anos (fora da faixa) → DCA5 = 0
    fam9 = [{"nasc": "2017-05-08", "frequenta": 3, "curso_freqtou": 6, "ano_serie_freqtou": 1}]  # 9 anos, EF9 1º → 0
    assert _fam([fam9], 1)["DCA5"] == 0
    # 10 anos com 0 anos de estudo → defasagem: 10-(7+0)=3 > 2 → DCA5 = 1
    fam10 = [{"nasc": "2016-05-08", "frequenta": 3, "curso_freqtou": 15}]  # 10 anos, nenhum curso
    assert _fam([fam10], 1)["DCA5"] == 1
    # 17 anos com 7 anos de estudo → 17-(7+7)=3 > 2 → 1
    fam17 = [{"nasc": "2009-05-08", "frequenta": 3, "curso_freqtou": 5, "ano_serie_freqtou": 4}]  # EF8 5ª-8ª 4º→8 anos
    # 8 anos: 17-(7+8)=2 ≤ 2 → 0
    assert _fam([fam17], 1)["DCA5"] == 0
    # 18 anos (fora da faixa) → 0
    fam18 = [{"nasc": "2008-05-08", "frequenta": 3, "curso_freqtou": 15}]
    assert _fam([fam18], 1)["DCA5"] == 0


def test_dca5_zero_out_sabe_ler():
    # 12 anos, não sabe ler → ANOS_ESTUDO = 0 (Passo 1)
    # 12-(7+0)=5 > 2 → DCA5 = 1
    fam = [
        {
            "nasc": "2014-05-08",
            "frequenta": 1,
            "curso_freq": 5,
            "ano_serie_freq": 7,
            "sabe_ler": 2,  # não sabe ler → força ANOS_ESTUDO = 0
        }
    ]
    assert _fam([fam], 1)["DCA5"] == 1


def test_dca5_familia_multipessoal():
    # Família: um adulto sem atraso + uma criança com atraso → DCA5 = 1
    fam = [
        {"nasc": "1980-05-08", "frequenta": 3, "curso_freqtou": 8, "ano_serie_freqtou": 3},  # adulto, EM 3º→11
        {"nasc": "2014-05-08", "frequenta": 3, "curso_freqtou": 15},  # 12 anos, nenhum curso → 0 anos
    ]
    assert _fam([fam], 1)["DCA5"] == 1


# ---------------------------------------------------------------------------
# Índice DCA
# ---------------------------------------------------------------------------


def test_indice_dca_todos_um():
    # Família com adolescente de 15 anos que trabalha (marcação), não estuda,
    # é analfabeto e tem defasagem → DCA1-DCA5 todos 1
    fam = [
        {
            "nasc": "2011-05-08",  # 15 anos
            "frequenta": 3,        # não estuda → DCA2 (15-17) e DCA3 (7-17) = 1
            "trab_infantil": 1,    # marcação → DCA1 = 1
            "sabe_ler": 2,         # analfabeto → DCA4 = 1, ANOS_ESTUDO=0 → DCA5=1
            "trabalhou": 2,
            "afastado": 2,
            "principal": 1,
        }
    ]
    resultado = _fam([fam], 1)
    assert resultado["DCA1"] == 1
    assert resultado["DCA2"] == 1
    assert resultado["DCA3"] == 1
    assert resultado["DCA4"] == 1
    assert resultado["DCA5"] == 1
    assert resultado["DCA"] == pytest.approx(1.0)


def test_indice_dca_todos_zero():
    # Adulto qualificado sem vulnerabilidades
    fam = [{"nasc": "1980-05-08", "frequenta": 1, "curso_freq": 13}]  # superior
    resultado = _fam([fam], 1)
    assert resultado["DCA"] == 0.0


def test_indice_dca_parcial():
    # Criança de 12 anos, estuda, mas é analfabeta → DCA4=1, DCA5=1 → DCA = 2/5
    fam = [
        {
            "nasc": "2014-05-08",
            "frequenta": 1,
            "curso_freq": 5,
            "ano_serie_freq": 7,
            "sabe_ler": 2,  # analfabeta → ANOS_ESTUDO=0, defasagem presente
        }
    ]
    resultado = _fam([fam], 1)
    assert resultado["DCA4"] == 1
    assert resultado["DCA5"] == 1
    assert resultado["DCA"] == pytest.approx(2 / 5)


# ---------------------------------------------------------------------------
# Estrutura de saída
# ---------------------------------------------------------------------------


def test_saida_colunas_e_uma_linha_por_familia():
    fams = [
        [{"nasc": "2011-05-08", "trabalhou": 1}],  # 15 anos trabalhando
        [{"nasc": "1996-01-01"}],  # adulto
    ]
    resultado = _calcular(fams)
    assert resultado.columns == [COD, "DCA1", "DCA2", "DCA3", "DCA4", "DCA5", "DCA"]
    assert resultado.height == 2
    assert all(resultado[c].dtype == pl.Int8 for c in ["DCA1", "DCA2", "DCA3", "DCA4", "DCA5"])
    assert resultado["DCA"].dtype == pl.Float64
    assert resultado["DCA"].is_between(0.0, 1.0).all()
