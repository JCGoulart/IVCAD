"""Tests for the synthetic BPC benefit generator."""

from __future__ import annotations

import os
import tempfile

import polars as pl

from synthetic.synthetic_bpc import (
    COLUNAS as _BPC_COLUNAS,
    gerar_bpc,
    gerar_bpc_df,
    escrever_bpc,
)


def test_bpc_has_required_columns(pbf_bpc_files):
    _, bpc_path = pbf_bpc_files
    df = pl.scan_csv(bpc_path, separator=";", encoding="utf8-lossy").collect()
    assert df.height > 0
    assert "VALOR PARCELA" in df.columns


class TestBpcRoundtrip:
    def test_gerar_bpc_df_columns(self):
        df = gerar_bpc_df(["12345678901"], seed=42)
        assert df.height > 0
        assert "VALOR PARCELA" in df.columns
        assert "NIS BENEFICI" + "\ufffd" + "RIO" in df.columns
        assert all(df.schema[c] == pl.Utf8 for c in df.columns)

    def test_gerar_bpc_df_empty_has_correct_schema(self):
        df = gerar_bpc_df([], seed=42)
        assert df.height == 0
        for col in _BPC_COLUNAS:
            assert col in df.columns, f"Missing column: {col}"
        assert all(df.schema[c] == pl.Utf8 for c in df.columns)

    def test_gerar_bpc_df_empty_is_header_only_csv(self):
        df = gerar_bpc_df([], seed=42)
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "empty_bpc.csv")
            escrever_bpc(df, csv_path)
            assert os.path.isfile(csv_path)
            df_read = pl.scan_csv(
                csv_path, separator=";", encoding="utf8-lossy"
            ).collect()
            assert df_read.height == 0
            assert set(df_read.columns) == set(_BPC_COLUNAS)

    def test_escrever_bpc_roundtrip(self):
        df = gerar_bpc_df(["33333333333"], seed=42)
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "bpc.csv")
            escrever_bpc(df, csv_path)
            assert os.path.isfile(csv_path)
            df_read = pl.scan_csv(
                csv_path, separator=";", encoding="utf8-lossy"
            ).collect()
            assert df_read.height == df.height

    def test_gerar_bpc_wrapper(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "bpc.csv")
            gerar_bpc(["11111111111"], csv_path, seed=42)
            assert os.path.isfile(csv_path)

    def test_gerar_bpc_wrapper_empty_creates_header_only(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "empty_bpc.csv")
            gerar_bpc([], csv_path, seed=42)
            assert os.path.isfile(csv_path)
            df = pl.scan_csv(
                csv_path, separator=";", encoding="utf8-lossy"
            ).collect()
            assert df.height == 0
            assert set(df.columns) == set(_BPC_COLUNAS)
