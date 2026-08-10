"""Testes da dimensão TQA — Trabalho e Qualificação de Adultos (TQA1–TQA5).

Referência fixa: ``2026-05-08``.
Faixa adulta: 18 a 59 anos.

Colunas novas:
- ``p.cod_principal_trab_memb``: 4=Empregado c/carteira, 6=Doméstico c/carteira,
  8=Militar/servidor, 9=Empregador (não formal na v1.0.6), 10=Estagiário,
  11=Aprendiz;
  demais códigos (3=Empregado s/carteira, etc.) são informais.
"""

import polars as pl
import pytest

from ivcad.indicadores import tqa

REF = "2026-05-08"

COD = "d.cod_familiar_fam"


def _montar(familias: list[list[dict]]) -> pl.DataFrame:
    """Constrói um DataFrame de pessoas a partir de listas de famílias.

    Cada pessoa é um dict com as chaves:
    ``nasc`` (YYYY-MM-DD), ``frequenta`` (1-4), ``sabe_ler`` (1-2),
    ``curso_freq``/``ano_serie_freq``/``curso_freqtou``/``ano_serie_freqtou``
    (para ANOS_ESTUDO), ``trabalhou`` (1-2), ``afastado`` (1-2),
    ``principal`` (1-11).
    """
    linhas = []
    for i, familia in enumerate(familias, start=1):
        for p in familia:
            linhas.append(
                {
                    COD: f"F{i:06d}",
                    "d.ref_cad": REF,
                    "p.dta_nasc_pessoa": p["nasc"],
                    "p.ind_frequenta_escola_memb": str(p.get("frequenta", 3)),
                    "p.cod_sabe_ler_escrever_memb": str(p.get("sabe_ler", 1)),
                    "p.cod_curso_frequenta_memb": str(v) if (v := p.get("curso_freq")) is not None else None,
                    "p.cod_ano_serie_frequenta_memb": str(v) if (v := p.get("ano_serie_freq")) is not None else None,
                    "p.cod_curso_frequentou_pessoa_memb": str(v) if (v := p.get("curso_freqtou")) is not None else None,
                    "p.cod_ano_serie_frequentou_memb": str(v) if (v := p.get("ano_serie_freqtou")) is not None else None,
                    "p.cod_trabalhou_memb": str(p.get("trabalhou", 2)),
                    "p.cod_afastado_trab_memb": str(p.get("afastado", 2)),
                    "p.cod_principal_trab_memb": str(p.get("principal", 3)),
                    "fx_renda_individual_808": str(p.get("fx_808", "0")),
                    "fx_renda_individual_805": str(p.get("fx_805", "0")),
                }
            )
    return pl.DataFrame(linhas)


def _calcular(familias: list[list[dict]]) -> pl.DataFrame:
    return tqa.calcular(_montar(familias))


def _fam(familias: list[list[dict]], indice: int) -> dict:
    cod = f"F{indice:06d}"
    row = _calcular(familias).filter(pl.col(COD) == cod)
    assert row.height == 1, f"Família {cod} não encontrada ou duplicada"
    return row.to_dicts()[0]


# ---------------------------------------------------------------------------
# ANOS_ESTUDO helpers (usados via curso/série)
# ---------------------------------------------------------------------------
# Adulto de 30 anos, não frequenta, estudou até 3º EM → ANOS_ESTUDO = 11
_ADULTO_EM_COMPLETO = {
    "nasc": "1996-05-08",
    "frequenta": 3,
    "curso_freqtou": 8,
    "ano_serie_freqtou": 3,
}
# Adulto de 30 anos, não frequenta, estudou até 2º EM → 10
_ADULTO_EM2 = dict(_ADULTO_EM_COMPLETO, ano_serie_freqtou=2)
# Adulto de 30 anos, não frequenta, EF completo (8 anos: 5ª-8ª, 4º) → 8
_ADULTO_EF_COMPLETO = dict(_ADULTO_EM_COMPLETO, curso_freqtou=5, ano_serie_freqtou=4)
# Adulto de 30 anos, não frequenta, EF 1ª-4ª 4º ano → 4
_ADULTO_EF4 = dict(_ADULTO_EM_COMPLETO, curso_freqtou=4, ano_serie_freqtou=4)
# Adulto de 30 anos, não frequenta, EF9 3º ano → 2
_ADULTO_EF2 = dict(_ADULTO_EM_COMPLETO, curso_freqtou=6, ano_serie_freqtou=3)
# Adulto de 30 anos, não frequenta, nenhum curso → 0
_ADULTO_NENHUM = dict(_ADULTO_EM_COMPLETO, curso_freqtou=15, ano_serie_freqtou=None)


# ---------------------------------------------------------------------------
# TQA1 — adulto analfabeto ou analfabeto funcional
# ---------------------------------------------------------------------------


def test_tqa1_analfabeto_sabe_ler_2():
    fam = [dict(_ADULTO_EM_COMPLETO, sabe_ler=2)]
    assert _fam([fam], 1)["TQA1"] == 1


def test_tqa1_analfabeto_funcional_3_anos_estudo():
    # ANOS_ESTUDO = 2 (EF9 3º ano) → ≤ 3 → 1
    fam = [_ADULTO_EF2]
    assert _fam([fam], 1)["TQA1"] == 1


def test_tqa1_nao_analfabeto_4_anos_estudo():
    # ANOS_ESTUDO = 4, sabe ler → 0
    fam = [_ADULTO_EF4]
    assert _fam([fam], 1)["TQA1"] == 0


def test_tqa1_bordas_idade():
    # 17 anos (fora da faixa) → 0 mesmo analfabeto
    fam17 = [{"nasc": "2009-05-08", "sabe_ler": 2, "frequenta": 3, "curso_freqtou": 15}]
    assert _fam([fam17], 1)["TQA1"] == 0
    # 18 anos analfabeto → 1
    fam18 = [{"nasc": "2008-05-08", "sabe_ler": 2, "frequenta": 3, "curso_freqtou": 15}]
    assert _fam([fam18], 1)["TQA1"] == 1
    # 59 anos analfabeto → 1
    fam59 = [{"nasc": "1967-05-08", "sabe_ler": 2, "frequenta": 3, "curso_freqtou": 15}]
    assert _fam([fam59], 1)["TQA1"] == 1
    # 60 anos (fora da faixa) → 0
    fam60 = [{"nasc": "1966-05-08", "sabe_ler": 2, "frequenta": 3, "curso_freqtou": 15}]
    assert _fam([fam60], 1)["TQA1"] == 0


# ---------------------------------------------------------------------------
# TQA2 — adulto sem fundamental completo (< 8 anos)
# ---------------------------------------------------------------------------


def test_tqa2_abaixo_de_8():
    fam = [_ADULTO_EF4]  # 4 anos < 8 → 1
    assert _fam([fam], 1)["TQA2"] == 1


def test_tqa2_exatamente_8():
    fam = [_ADULTO_EF_COMPLETO]  # 8 anos, NOT < 8 → 0
    assert _fam([fam], 1)["TQA2"] == 0


def test_tqa2_7_anos():
    # Adulto que frequentou até EF9 8º ano → 7 (< 8) → 1
    adulto = dict(_ADULTO_EM_COMPLETO, curso_freqtou=6, ano_serie_freqtou=8)
    assert _fam([[adulto]], 1)["TQA2"] == 1


def test_tqa2_bordas_idade():
    # 17 anos sem fundamental → 0 (fora da faixa)
    fam17 = [{"nasc": "2009-05-08", "frequenta": 3, "curso_freqtou": 6, "ano_serie_freqtou": 3}]
    assert _fam([fam17], 1)["TQA2"] == 0
    # 18 anos com EF incompleto → 1
    fam18 = [{"nasc": "2008-05-08", "frequenta": 3, "curso_freqtou": 4, "ano_serie_freqtou": 2}]
    assert _fam([fam18], 1)["TQA2"] == 1


# ---------------------------------------------------------------------------
# TQA3 — adulto sem médio completo (< 11 anos)
# ---------------------------------------------------------------------------


def test_tqa3_abaixo_de_11():
    fam = [_ADULTO_EM2]  # 10 anos < 11 → 1
    assert _fam([fam], 1)["TQA3"] == 1


def test_tqa3_exatamente_11():
    fam = [_ADULTO_EM_COMPLETO]  # 11 anos, NOT < 11 → 0
    assert _fam([fam], 1)["TQA3"] == 0


def test_tqa3_com_fundamental_completo():
    fam = [_ADULTO_EF_COMPLETO]  # 8 < 11 → 1
    assert _fam([fam], 1)["TQA3"] == 1


def test_tqa3_bordas_idade():
    # 59 anos sem médio → 1
    fam59 = [{"nasc": "1967-05-08", "frequenta": 3, "curso_freqtou": 5, "ano_serie_freqtou": 4}]
    assert _fam([fam59], 1)["TQA3"] == 1
    # 60 anos (fora da faixa) → 0 mesmo sem médio
    fam60 = [{"nasc": "1966-05-08", "frequenta": 3, "curso_freqtou": 5, "ano_serie_freqtou": 4}]
    assert _fam([fam60], 1)["TQA3"] == 0


# ---------------------------------------------------------------------------
# TQA4 — nenhum adulto ocupado (NOT any occupied)
# ---------------------------------------------------------------------------


def test_tqa4_todos_ocupados():
    # Casal, ambos trabalham → TQA4 = 0
    fam = [
        dict(_ADULTO_EM_COMPLETO, trabalhou=1),
        dict(_ADULTO_EM_COMPLETO, trabalhou=1),
    ]
    assert _fam([fam], 1)["TQA4"] == 0


def test_tqa4_afastado_conta_como_ocupado():
    # trabalhou=2, afastado=1 → ocupado → TQA4 = 0
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=2, afastado=1)]
    assert _fam([fam], 1)["TQA4"] == 0


def test_tqa4_afastado_nao_trabalhou_nao_ocupado():
    # trabalhou=2, afastado=2 → NÃO ocupado → TQA4 = 1
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=2, afastado=2)]
    assert _fam([fam], 1)["TQA4"] == 1


def test_tqa4_sem_adultos_18_59():
    # Família com idoso 70 e criança 5: sem adultos 18-59 → ninguém ocupado → 1
    fam = [
        {"nasc": "1956-05-08", "frequenta": 3, "trabalhou": 1},  # 70 anos
        {"nasc": "2021-05-08", "frequenta": 3, "trabalhou": 2},  # 5 anos
    ]
    assert _fam([fam], 1)["TQA4"] == 1


def test_tqa4_um_ocupado_um_nao():
    # Casal: um ocupado, um não → 1 adulto ocupado → TQA4 = 0
    fam = [
        dict(_ADULTO_EM_COMPLETO, trabalhou=1),
        dict(_ADULTO_EM_COMPLETO, trabalhou=2, afastado=2),
    ]
    assert _fam([fam], 1)["TQA4"] == 0


# ---------------------------------------------------------------------------
# TQA5 — nenhum adulto ocupado no setor formal
# ---------------------------------------------------------------------------


def test_tqa5_todos_informais():
    # Adultos ocupados mas informais (principal=3) → TQA5 = 1
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, principal=3)]
    assert _fam([fam], 1)["TQA5"] == 1


def test_tqa5_um_formal():
    for cod in (4, 6, 8, 10, 11):
        fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, principal=cod)]
        assert _fam([fam], 1)["TQA5"] == 0, f"principal={cod}"


def test_tqa5_empregador_nao_e_formal_na_versao_1_0_6():
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, principal=9)]
    assert _fam([fam], 1)["TQA5"] == 1


def test_tqa5_misto_informal_formal():
    # Um adulto informal (3) e um formal (4) → há formal → TQA5 = 0
    fam = [
        dict(_ADULTO_EM_COMPLETO, trabalhou=1, principal=3),
        dict(_ADULTO_EM_COMPLETO, trabalhou=1, principal=4),
    ]
    assert _fam([fam], 1)["TQA5"] == 0


def test_tqa5_sem_adultos_18_59():
    # Só idoso e criança: sem adultos → nenhum no formal → 1
    fam = [
        {"nasc": "1956-05-08", "frequenta": 3, "trabalhou": 1, "principal": 4},  # 70
        {"nasc": "2021-05-08", "frequenta": 3, "trabalhou": 2},                  # 5
    ]
    assert _fam([fam], 1)["TQA5"] == 1


# ---------------------------------------------------------------------------
# TQA6 — nenhum adulto ocupado com renda ≥ 1 SM (faixa min ≥ 4)
# ---------------------------------------------------------------------------


def test_tqa6_faixa_4_conta_como_1_sm():
    # Faixa 4 (> ½ SM e ≤ 1 SM) atinge 1 SM → TQA6 = 0 (há alguém ≥ 1 SM)
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, fx_808=4, fx_805=4)]
    assert _fam([fam], 1)["TQA6"] == 0


def test_tqa6_faixa_3_nao_atinge():
    # Faixa 3 ≤ ½ SM, não chega a 1 SM → TQA6 = 1
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, fx_808=3, fx_805=3)]
    assert _fam([fam], 1)["TQA6"] == 1


def test_tqa6_min_conservador():
    # fx_808=5 (>1 SM), fx_805=3 (≤½ SM) → min = 3 < 4 → TQA6 = 1
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, fx_808=5, fx_805=3)]
    assert _fam([fam], 1)["TQA6"] == 1


def test_tqa6_sem_adultos_18_59():
    fam = [
        {"nasc": "1956-05-08", "frequenta": 3, "trabalhou": 1, "fx_808": 7, "fx_805": 7},
        {"nasc": "2021-05-08", "frequenta": 3, "trabalhou": 2},
    ]
    assert _fam([fam], 1)["TQA6"] == 1


# ---------------------------------------------------------------------------
# TQA7 — nenhum adulto ocupado com renda ≥ 2 SM (faixa min ≥ 5)
# ---------------------------------------------------------------------------


def test_tqa7_faixa_5_conta_como_2_sm():
    # Faixa 5 (> 1 SM e ≤ 2 SM) atinge 2 SM → TQA7 = 0
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, fx_808=5, fx_805=5)]
    assert _fam([fam], 1)["TQA7"] == 0


def test_tqa7_faixa_4_nao_atinge():
    # Faixa 4 só chega a 1 SM → TQA7 = 1
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, fx_808=4, fx_805=4)]
    assert _fam([fam], 1)["TQA7"] == 1


def test_tqa7_faixa_6_e_7():
    for fx in (6, 7):
        fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, fx_808=fx, fx_805=fx)]
        assert _fam([fam], 1)["TQA7"] == 0, f"fx={fx}"


def test_tqa7_min_conservador():
    # fx_808=6 (>2 SM), fx_805=4 (≤1 SM) → min = 4 < 5 → TQA7 = 1
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, fx_808=6, fx_805=4)]
    assert _fam([fam], 1)["TQA7"] == 1


def test_tqa7_sem_adultos_18_59():
    fam = [
        {"nasc": "1956-05-08", "frequenta": 3, "trabalhou": 1, "fx_808": 7, "fx_805": 7},
    ]
    assert _fam([fam], 1)["TQA7"] == 1


# ---------------------------------------------------------------------------
# Índice TQA
# ---------------------------------------------------------------------------


def test_indice_tqa_todos_um():
    # Adulto 30, sabe_ler=2 (força ANOS_ESTUDO=0 via Passo 1), não trabalha.
    # TQA1 (sabe_ler=2)=1, TQA2 (0<8)=1, TQA3 (0<11)=1, TQA4 (não ocupado)=1,
    # TQA5 (vacuous: não ocupado → ninguém no formal)=1,
    # TQA6/TQA7 (vacuous: não ocupado → ninguém com renda)=1.
    # TQA = 1.0
    fam = [dict(_ADULTO_EF4, sabe_ler=2, trabalhou=2, afastado=2)]
    resultado = _fam([fam], 1)
    for c in ["TQA1", "TQA2", "TQA3", "TQA4", "TQA5", "TQA6", "TQA7"]:
        assert resultado[c] == 1, f"{c} deveria ser 1"
    assert resultado["TQA"] == pytest.approx(1.0)


def test_indice_tqa_todos_zero():
    # Adulto 30, EM completo (11 anos), ocupado formal, renda alta (fx=7)
    fam = [dict(_ADULTO_EM_COMPLETO, trabalhou=1, principal=4, fx_808=7, fx_805=7)]
    resultado = _fam([fam], 1)
    for c in ["TQA1", "TQA2", "TQA3", "TQA4", "TQA5", "TQA6", "TQA7"]:
        assert resultado[c] == 0, f"{c} deveria ser 0"
    assert resultado["TQA"] == 0.0


def test_indice_tqa_parcial():
    # Adulto com EM completo (11) e ocupado formal com renda alta → TQA1-7=0,
    # exceto TQA3: sem superior (11 < 11? Não, 11 NOT < 11 → TQA3=0).
    # Hmm, todos zero nesse caso.
    # Vamos usar: adulto sem EM (10 anos), ocupado formal (TQA5=0), renda fx=7:
    # TQA1=0, TQA2=0, TQA3=1 (10<11), TQA4=0, TQA5=0, TQA6=0, TQA7=0 → 1/7
    fam = [dict(_ADULTO_EM2, trabalhou=1, principal=4, fx_808=7, fx_805=7)]
    resultado = _fam([fam], 1)
    assert resultado["TQA3"] == 1
    assert resultado["TQA4"] == 0
    assert resultado["TQA5"] == 0
    assert resultado["TQA"] == pytest.approx(1 / 7)


# ---------------------------------------------------------------------------
# Estrutura de saída
# ---------------------------------------------------------------------------


def test_saida_colunas_e_uma_linha_por_familia():
    fams = [
        [dict(_ADULTO_EM_COMPLETO, sabe_ler=2, trabalhou=1)],
        [dict(_ADULTO_EM_COMPLETO)],
    ]
    resultado = _calcular(fams)
    assert resultado.columns == [COD, "TQA1", "TQA2", "TQA3", "TQA4", "TQA5", "TQA6", "TQA7", "TQA"]
    assert resultado.height == 2
    assert all(resultado[c].dtype == pl.Int8 for c in resultado.columns if c.startswith("TQA") and c != "TQA")
    assert resultado["TQA"].dtype == pl.Float64
    assert resultado["TQA"].is_between(0.0, 1.0).all()
