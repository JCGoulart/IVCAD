"""Tests for the documented field-to-indicator mapping."""

from ivcad.indicadores._comum import COLUNAS_ANOS_ESTUDO
from ivcad.mapeamento import MAPEAMENTO, REFERENCIA_FICHA_IN084, VERSAO_METODOLOGIA_OFICIAL


def test_tqa_mapping_documents_all_education_dependencies():
    """TQA1-TQA3 document every input used to derive years of study."""
    for indicador in ("TQA1", "TQA2", "TQA3"):
        assert set(COLUNAS_ANOS_ESTUDO) <= set(MAPEAMENTO[indicador]["campos"])


def test_tqa_mapping_documents_work_and_income_dependencies():
    """TQA4-TQA7 document the work and income fields used by each rule."""
    assert {
        "p.cod_trabalhou_memb",
        "p.cod_afastado_trab_memb",
    } <= set(MAPEAMENTO["TQA4"]["campos"])
    assert {
        "p.cod_trabalhou_memb",
        "p.cod_afastado_trab_memb",
        "p.cod_principal_trab_memb",
    } <= set(MAPEAMENTO["TQA5"]["campos"])
    for indicador in ("TQA6", "TQA7"):
        assert {
            "p.cod_trabalhou_memb",
            "p.cod_afastado_trab_memb",
            "p.fx_renda_individual_808",
            "p.fx_renda_individual_805",
        } <= set(MAPEAMENTO[indicador]["campos"])


def test_dr_mapping_documents_external_benefit_sources():
    """DR2/DR4 rules identify the external PBF/BPC dependency."""
    assert "folha externa" in MAPEAMENTO["DR2"]["regra"]
    assert "PBF" in MAPEAMENTO["DR2"]["regra"]
    assert "folha externa" in MAPEAMENTO["DR4"]["regra"]
    assert "BPC" in MAPEAMENTO["DR4"]["regra"]


def test_all_indicators_have_methodological_traceability():
    assert len(MAPEAMENTO) == 40
    assert all(
        indicador["versao_oficial"] == VERSAO_METODOLOGIA_OFICIAL
        and indicador["referencia"] == REFERENCIA_FICHA_IN084
        and indicador["status_metodologico"]
        for indicador in MAPEAMENTO.values()
    )


def test_tqa5_documents_versioned_empregador_adaptation():
    assert MAPEAMENTO["TQA5"]["versao_oficial"] == "1.0.6"
    assert MAPEAMENTO["TQA5"]["status_metodologico"] == "equivalente_na_versao_1_0_6"
