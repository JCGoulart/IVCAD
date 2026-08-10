"""Tests for synthetic CECAD data generation — structure, determinism, config.

Includes the deterministic baseline that locks schema, family count, row
count, and a small set of stable statistics for ``gerar_cecad(n_familias=10,
seed=42)``.
"""

from __future__ import annotations

from dataclasses import FrozenInstanceError

import polars as pl
import pytest

from synthetic.builder import CecadGenerator
from synthetic.config import CecadConfig
from synthetic.synthetic_cecad import gerar_cecad


# ---------------------------------------------------------------------------
# CECAD structure tests
# ---------------------------------------------------------------------------


def test_cecad_has_required_columns(cecad_df):
    required = {
        "d.cod_familiar_fam",
        "d.ref_cad",
        "p.dta_nasc_pessoa",
        "p.cod_sexo_pessoa",
        "p.cod_deficiencia_memb",
        "p.ind_frequenta_escola_memb",
        "p.cod_parentesco_rf_pessoa",
        "p.cod_sabe_ler_escrever_memb",
        "p.num_nis_pessoa_atual",
        "d.vlr_renda_media_fam",
        "d.vlr_renda_total_fam",
        "d.marc_pbf",
    }
    missing = required - set(cecad_df.columns)
    assert not missing, f"Missing columns: {missing}"


def test_cecad_all_string_columns(cecad_df):
    non_string = [c for c in cecad_df.columns if cecad_df.schema[c] != pl.Utf8]
    assert not non_string, f"Non-string columns found: {non_string}"


def test_cecad_has_multiple_families(cecad_df):
    n_fams = cecad_df.select("d.cod_familiar_fam").n_unique()
    assert n_fams >= 100


def test_cecad_has_people_per_family(cecad_df):
    sizes = cecad_df.group_by("d.cod_familiar_fam").len()
    assert sizes["len"].min() >= 1


# ---------------------------------------------------------------------------
# Deterministic generation and config override tests
# ---------------------------------------------------------------------------


def test_gerar_cecad_delegates_to_generator():
    """gerar_cecad must produce identical output to CecadGenerator().generate()."""
    df1 = gerar_cecad(n_familias=100, seed=123)
    df2 = CecadGenerator().generate(n_familias=100, seed=123)
    assert df1.shape == df2.shape
    assert df1.equals(df2)


def test_generator_different_seeds_different_output():
    df1 = CecadGenerator().generate(n_familias=50, seed=1)
    df2 = CecadGenerator().generate(n_familias=50, seed=2)
    # The shape may differ because family sizes are random.
    # Just verify the NIS sets differ (extremely unlikely to collide).
    nis1 = set(df1["p.num_nis_pessoa_atual"].to_list())
    nis2 = set(df2["p.num_nis_pessoa_atual"].to_list())
    assert nis1 != nis2


def test_config_override_changes_output():
    """A config with renda_media_zero_prob=1.0 must produce all-zero incomes."""
    cfg = CecadConfig(renda_media_zero_prob=1.0)
    df = CecadGenerator(cfg).generate(n_familias=100, seed=42)
    incomes = df["d.vlr_renda_media_fam"].to_list()
    assert all(float(v) == 0.0 for v in incomes)


def test_config_override_deficiencia():
    """A config with deficiencia_prob=1.0 must mark all persons as disabled."""
    cfg = CecadConfig(deficiencia_prob=1.0)
    df = CecadGenerator(cfg).generate(n_familias=100, seed=42)
    assert (df["p.cod_deficiencia_memb"] == "1").all()


def test_config_preserves_output_schema():
    cfg = CecadConfig(renda_media_zero_prob=0.80, pbf_prob=0.90)
    df = CecadGenerator(cfg).generate(n_familias=50, seed=1)
    assert all(df.schema[c] == pl.Utf8 for c in df.columns)


# ---------------------------------------------------------------------------
# Deterministic baseline (small sample, stable properties)
# ---------------------------------------------------------------------------


def test_gerar_cecad_baseline_schema_and_counts():
    """Lock schema, family count, and row count for n_familias=10, seed=42."""
    df = gerar_cecad(n_familias=10, seed=42)

    # Schema: all columns must be present and Utf8
    expected_columns = {
        "d.cod_familiar_fam", "d.ref_cad", "d.vlr_renda_media_fam",
        "d.vlr_renda_total_fam", "d.marc_pbf", "d.cod_especie_domic_fam",
        "d.marc_sit_rua", "d.qtd_pessoas_domic_fam",
        "d.qtd_comodos_dormitorio_fam", "d.val_desp_aluguel_fam",
        "d.cod_material_piso_fam", "d.cod_material_domic_fam",
        "d.cod_abaste_agua_domic_fam", "d.cod_banheiro_domic_fam",
        "d.cod_escoa_sanitario_domic_fam", "d.cod_destino_lixo_domic_fam",
        "d.cod_iluminacao_domic_fam", "p.dta_nasc_pessoa",
        "p.cod_sexo_pessoa", "p.cod_deficiencia_memb",
        "p.ind_frequenta_escola_memb", "p.cod_parentesco_rf_pessoa",
        "p.cod_sabe_ler_escrever_memb", "p.cod_curso_frequenta_memb",
        "p.cod_ano_serie_frequenta_memb",
        "p.cod_curso_frequentou_pessoa_memb",
        "p.cod_ano_serie_frequentou_memb",
        "p.ind_trabalho_infantil_pessoa", "p.cod_trabalhou_memb",
        "p.cod_afastado_trab_memb", "p.cod_principal_trab_memb",
        "p.fx_renda_individual_808", "p.fx_renda_individual_805",
        "p.num_nis_pessoa_atual", "p.marc_sit_rua",
    }
    missing = expected_columns - set(df.columns)
    assert not missing, f"Missing baseline columns: {missing}"
    assert all(df.schema[c] == pl.Utf8 for c in df.columns)

    n_fams = df.select("d.cod_familiar_fam").n_unique()
    assert n_fams == 10, f"Expected 10 families, got {n_fams}"

    assert df.height == 43, f"Expected 43 rows for the compatibility baseline, got {df.height}"

    first = df.row(0, named=True)
    assert first["d.cod_familiar_fam"] == "F000001"
    assert first["p.dta_nasc_pessoa"] == "1999-11-02"
    assert first["p.num_nis_pessoa_atual"] == "13440517697"

    # Stable statistics (deterministic for this seed)
    zero_income = df.select(
        (pl.col("d.vlr_renda_media_fam").cast(pl.Float64) == 0.0).alias("z")
    )["z"].sum()
    assert zero_income == 28

    pbf_marked = df.select(
        (pl.col("d.marc_pbf") == "1").alias("pbf")
    )["pbf"].sum()
    assert pbf_marked == 21


# ---------------------------------------------------------------------------
# CecadConfig validation tests
# ---------------------------------------------------------------------------


class TestCecadConfig:
    def test_default_creates(self):
        cfg = CecadConfig()
        assert cfg.ref_date == "2026-05-08"
        assert cfg.renda_media_zero_prob == 0.35

    def test_rejects_prob_out_of_range(self):
        with pytest.raises(ValueError, match="renda_media_zero_prob"):
            CecadConfig(renda_media_zero_prob=1.5)
        with pytest.raises(ValueError, match="renda_media_zero_prob"):
            CecadConfig(renda_media_zero_prob=-0.1)
        with pytest.raises(ValueError, match="deficiencia_prob"):
            CecadConfig(deficiencia_prob=2.0)

    def test_rejects_empty_idade_faixas(self):
        with pytest.raises(ValueError, match="idade_faixas must not be empty"):
            CecadConfig(idade_faixas=())

    def test_rejects_bad_idade_faixas_lo_gt_hi(self):
        with pytest.raises(ValueError, match="lo=10 > hi=5"):
            CecadConfig(idade_faixas=((10, 5, 0.5),))

    def test_rejects_negative_idade_prob(self):
        with pytest.raises(ValueError, match="negative probability"):
            CecadConfig(idade_faixas=((0, 3, -0.1),))

    def test_rejects_wrong_tamanho_pesos_length(self):
        with pytest.raises(ValueError, match="must have 12 entries"):
            CecadConfig(tamanho_pesos=(0.5, 0.5))

    def test_rejects_negative_tamanho_peso(self):
        with pytest.raises(ValueError, match="negative weight"):
            CecadConfig(
                tamanho_pesos=(0.08, -0.01, 0.18, 0.22, 0.15, 0.09, 0.06, 0.04, 0.03, 0.01, 0.005, 0.005),
            )

    def test_frozen_prevents_mutation(self):
        cfg = CecadConfig()
        with pytest.raises(FrozenInstanceError):
            setattr(cfg, "renda_media_zero_prob", 0.99)
