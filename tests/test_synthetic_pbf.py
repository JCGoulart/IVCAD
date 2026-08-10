"""Tests for the synthetic PBF benefit generator."""

from __future__ import annotations

import os
import tempfile

import polars as pl

from synthetic.synthetic_pbf import (
    COLUNAS as _PBF_COLUNAS,
    gerar_pbf,
    gerar_pbf_df,
    escrever_pbf,
)


def test_pbf_has_required_columns(pbf_bpc_files):
    pbf_path, _ = pbf_bpc_files
    df = pl.scan_csv(pbf_path, separator=";", encoding="utf8-lossy").collect()
    assert df.height > 0
    assert "NIS FAVORECIDO" in df.columns
    assert "VALOR PARCELA" in df.columns


class TestPbfRoundtrip:
    def test_gerar_pbf_df_columns(self):
        df = gerar_pbf_df(["12345678901", "98765432109"], seed=42)
        assert df.height > 0
        assert "NIS FAVORECIDO" in df.columns
        assert "VALOR PARCELA" in df.columns
        assert all(df.schema[c] == pl.Utf8 for c in df.columns)

    def test_gerar_pbf_df_empty_has_correct_schema(self):
        df = gerar_pbf_df([], seed=42)
        assert df.height == 0
        for col in _PBF_COLUNAS:
            assert col in df.columns, f"Missing column: {col}"
        assert all(df.schema[c] == pl.Utf8 for c in df.columns)

    def test_gerar_pbf_df_empty_is_header_only_csv(self):
        df = gerar_pbf_df([], seed=42)
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "empty_pbf.csv")
            escrever_pbf(df, csv_path)
            assert os.path.isfile(csv_path)
            df_read = pl.scan_csv(
                csv_path, separator=";", encoding="utf8-lossy"
            ).collect()
            assert df_read.height == 0
            assert set(df_read.columns) == set(_PBF_COLUNAS)

    def test_escrever_pbf_roundtrip(self):
        df = gerar_pbf_df(["11111111111", "22222222222"], seed=42)
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "pbf.csv")
            escrever_pbf(df, csv_path)
            assert os.path.isfile(csv_path)
            df_read = pl.scan_csv(
                csv_path, separator=";", encoding="utf8-lossy"
            ).collect()
            assert df_read.height == df.height
            assert "NIS FAVORECIDO" in df_read.columns

    def test_gerar_pbf_wrapper(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "pbf.csv")
            gerar_pbf(["11111111111"], csv_path, seed=42)
            assert os.path.isfile(csv_path)
            df = pl.scan_csv(
                csv_path, separator=";", encoding="utf8-lossy"
            ).collect()
            assert df.height > 0

    def test_gerar_pbf_wrapper_empty_creates_header_only(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "empty_pbf.csv")
            gerar_pbf([], csv_path, seed=42)
            assert os.path.isfile(csv_path)
            df = pl.scan_csv(
                csv_path, separator=";", encoding="utf8-lossy"
            ).collect()
            assert df.height == 0
            assert set(df.columns) == set(_PBF_COLUNAS)
