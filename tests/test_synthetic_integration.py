"""Integration tests for the synthetic data pipeline with IVCAD.

Covers the IVCAD pipeline, CLI, CSV roundtrip, and scenario presets.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile

import polars as pl
import pyarrow.parquet as parquet
import pytest

from ivcad import cli, ivcad
from ivcad.indicadores import dr
from synthetic.builder import CecadGenerator
from synthetic.config import CecadConfig
from synthetic.scenarios import ScenarioRegistry
from synthetic.synthetic_pbf import gerar_pbf
from synthetic.synthetic_bpc import gerar_bpc


# ---------------------------------------------------------------------------
# IVCAD pipeline integration tests
# ---------------------------------------------------------------------------


def test_ivcad_runs_with_synthetic_data(cecad_df, pbf_bpc_files):
    pbf_path, bpc_path = pbf_bpc_files
    pbf_lf = dr.carregar_pbf(pbf_path)
    bpc_lf = dr.carregar_bpc(bpc_path)
    resultado = ivcad.calcular(cecad_df.lazy(), pbf_lf=pbf_lf, bpc_lf=bpc_lf)

    assert resultado.height > 0
    assert "IVCAD" in resultado.columns
    assert resultado["IVCAD"].dtype == pl.Float64
    assert resultado["IVCAD"].is_between(0.0, 1.0).all()


def test_cli_accepts_prefixed_tqa_columns(cecad_df, tmp_path):
    """Verify the CLI validation accepts the production ``p.fx_*`` schema."""
    entrada = tmp_path / "cadunico.parquet"
    saida = tmp_path / "resultado.parquet"
    cecad_df.write_parquet(entrada)

    cli.main(["calcular", str(entrada), "--saida", str(saida)])

    assert saida.is_file()
    assert pl.read_parquet(saida).height == cecad_df["d.cod_familiar_fam"].n_unique()


def test_cli_writes_reproducibility_metadata(cecad_df, tmp_path):
    entrada = tmp_path / "cadunico.parquet"
    saida = tmp_path / "resultado.parquet"
    cecad_df.write_parquet(entrada)

    cli.main(["calcular", str(entrada), "--saida", str(saida)])

    metadata = parquet.read_metadata(saida).metadata or {}
    assert metadata[b"ivcad.versao_metodologia_oficial_alvo"] == b"1.0.6"
    assert metadata[b"ivcad.competencia_pbf"] == "não fornecida".encode()
    assert "filtro oficial não aplicado".encode() in metadata[b"ivcad.universo_calculado"]
    assert "d.cod_familiar_fam" in pl.read_parquet(saida).columns


def test_cli_module_help():
    """``python -m ivcad.cli --help`` exits successfully."""
    result = subprocess.run(
        [sys.executable, "-m", "ivcad.cli", "--help"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0
    assert "usage" in result.stdout.lower() or result.stdout.strip() != ""


def test_all_40_indicators_present(cecad_df, pbf_bpc_files):
    pbf_path, bpc_path = pbf_bpc_files
    pbf_lf = dr.carregar_pbf(pbf_path)
    bpc_lf = dr.carregar_bpc(bpc_path)
    resultado = ivcad.calcular(cecad_df.lazy(), pbf_lf=pbf_lf, bpc_lf=bpc_lf)

    expected = [
        "NC1", "NC2", "NC3", "NC4", "NC5", "NC6", "NC7",
        "DPI1", "DPI2", "DPI3",
        "DCA1", "DCA2", "DCA3", "DCA4", "DCA5",
        "TQA1", "TQA2", "TQA3", "TQA4", "TQA5", "TQA6", "TQA7",
        "DR1", "DR2", "DR3", "DR4",
        "CH1", "CH2", "CH3", "CH4", "CH5", "CH6", "CH7", "CH8",
        "CH9", "CH10", "CH11", "CH12", "CH13", "CH14",
    ]
    missing = [c for c in expected if c not in resultado.columns]
    assert not missing, f"Missing indicators: {missing}"


def test_all_indicators_exercised(cecad_df, pbf_bpc_files):
    pbf_path, bpc_path = pbf_bpc_files
    pbf_lf = dr.carregar_pbf(pbf_path)
    bpc_lf = dr.carregar_bpc(bpc_path)
    resultado = ivcad.calcular(cecad_df.lazy(), pbf_lf=pbf_lf, bpc_lf=bpc_lf)

    exercised = []
    not_exercised = []
    for col in resultado.columns:
        if col.startswith(("NC", "DPI", "DCA", "TQA", "DR", "CH")) and col != "IVCAD":
            if resultado[col].sum() > 0:
                exercised.append(col)
            else:
                not_exercised.append(col)

    # At least 90% of indicators should be exercised
    total = len(exercised) + len(not_exercised)
    rate = len(exercised) / total if total > 0 else 0
    assert rate >= 0.9, (
        f"Only {len(exercised)}/{total} indicators exercised. "
        f"Not exercised: {not_exercised}"
    )


# ---------------------------------------------------------------------------
# CSV input test (CLI feature)
# ---------------------------------------------------------------------------


def test_cecad_csv_roundtrip(cecad_df):
    """Verify that CECAD data can be saved as CSV and read back."""
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
        csv_path = f.name
    try:
        cecad_df.write_csv(csv_path)
        df_csv = pl.scan_csv(csv_path).collect()
        assert df_csv.shape == cecad_df.shape
        assert set(df_csv.columns) == set(cecad_df.columns)
    finally:
        os.unlink(csv_path)


# ---------------------------------------------------------------------------
# Scenario smoke / schema tests
# ---------------------------------------------------------------------------


class TestScenarios:
    def test_registry_names(self):
        names = ScenarioRegistry.names()
        assert "balanced" in names
        assert "high_vulnerability" in names

    def test_registry_get_balanced(self):
        cfg = ScenarioRegistry.get("balanced")
        assert isinstance(cfg, CecadConfig)
        assert cfg.renda_media_zero_prob == 0.35

    def test_registry_get_high_vulnerability(self):
        cfg = ScenarioRegistry.get("high_vulnerability")
        assert cfg.deficiencia_prob > 0.05
        assert cfg.renda_media_zero_prob > 0.35

    def test_registry_unknown_raises(self):
        with pytest.raises(KeyError):
            ScenarioRegistry.get("nonexistent")

    def test_balanced_generates_valid_cecad(self):
        cfg = ScenarioRegistry.get("balanced")
        df = CecadGenerator(cfg).generate(n_familias=50, seed=42)
        assert df.height > 0
        assert "d.cod_familiar_fam" in df.columns
        assert all(df.schema[c] == pl.Utf8 for c in df.columns)

    def test_high_vulnerability_generates_valid_cecad(self):
        cfg = ScenarioRegistry.get("high_vulnerability")
        df = CecadGenerator(cfg).generate(n_familias=50, seed=42)
        assert df.height > 0
        assert all(df.schema[c] == pl.Utf8 for c in df.columns)

    def test_high_vulnerability_ivcad(self):
        """High-vulnerability scenario must survive the full IVCAD pipeline."""
        cfg = ScenarioRegistry.get("high_vulnerability")
        df_cecad = CecadGenerator(cfg).generate(n_familias=100, seed=42)

        nis = list(set(df_cecad["p.num_nis_pessoa_atual"].to_list()))
        with tempfile.TemporaryDirectory() as tmpdir:
            pbf_path = os.path.join(tmpdir, "pbf.csv")
            bpc_path = os.path.join(tmpdir, "bpc.csv")
            gerar_pbf(nis, pbf_path, seed=43)
            gerar_bpc(nis, bpc_path, seed=44)

            pbf_lf = dr.carregar_pbf(pbf_path)
            bpc_lf = dr.carregar_bpc(bpc_path)
            resultado = ivcad.calcular(df_cecad.lazy(), pbf_lf=pbf_lf, bpc_lf=bpc_lf)

            assert resultado.height > 0
            assert "IVCAD" in resultado.columns
            assert resultado["IVCAD"].dtype == pl.Float64
            assert resultado["IVCAD"].is_between(0.0, 1.0).all()


# ---------------------------------------------------------------------------
# CLI: ``python -m synthetic.generate_all --help``
# ---------------------------------------------------------------------------


def test_generate_all_help():
    """``python -m synthetic.generate_all --help`` exits successfully."""
    result = subprocess.run(
        [sys.executable, "-m", "synthetic.generate_all", "--help"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0
    assert "n-familias" in result.stdout.lower() or "uf-profile" in result.stdout.lower()
