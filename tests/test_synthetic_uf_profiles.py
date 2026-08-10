"""Tests for legacy and corrected PBF/BPC UF distributions."""

from __future__ import annotations

import pytest

from synthetic._utils import get_uf_distribution
from synthetic.synthetic_bpc import gerar_bpc_df
from synthetic.synthetic_pbf import gerar_pbf_df


class TestUfProfile:
    def test_legacy_is_default_pbf(self):
        assert gerar_pbf_df(["11111111111"], seed=42).height > 0

    def test_legacy_is_default_bpc(self):
        assert gerar_bpc_df(["11111111111"], seed=42).height > 0

    def test_legacy_pbf_contains_rr_not_df(self):
        vals, _ = get_uf_distribution("legacy", programa="pbf")
        assert "RR" in vals
        assert "DF" not in vals

    def test_legacy_bpc_contains_rr_not_df(self):
        vals, _ = get_uf_distribution("legacy", programa="bpc")
        assert "RR" in vals
        assert "DF" not in vals

    def test_corrected_pbf_contains_df(self):
        vals, _ = get_uf_distribution("corrected", programa="pbf")
        assert "DF" in vals
        assert "RR" in vals

    def test_corrected_bpc_contains_df(self):
        vals, _ = get_uf_distribution("corrected", programa="bpc")
        assert "DF" in vals
        assert "RR" in vals

    def test_corrected_pbf_has_same_len_as_legacy(self):
        legacy, _ = get_uf_distribution("legacy", programa="pbf")
        corrected, _ = get_uf_distribution("corrected", programa="pbf")
        assert len(corrected) == len(legacy)

    def test_corrected_bpc_has_one_more_than_legacy(self):
        legacy, _ = get_uf_distribution("legacy", programa="bpc")
        corrected, _ = get_uf_distribution("corrected", programa="bpc")
        assert len(corrected) == len(legacy) + 1

    def test_invalid_profile_raises_valueerror(self):
        with pytest.raises(ValueError, match="Invalid uf_profile="):
            get_uf_distribution("bogus", programa="pbf")

    def test_corrected_pbf_df_generates(self):
        df = gerar_pbf_df(["11111111111"], seed=42, uf_profile="corrected")
        assert df.height > 0
        assert "NIS FAVORECIDO" in df.columns

    def test_corrected_bpc_df_generates(self):
        df = gerar_bpc_df(["11111111111"], seed=42, uf_profile="corrected")
        assert df.height > 0
        assert "VALOR PARCELA" in df.columns

    def test_invalid_uf_profile_raises_in_gerar_pbf_df(self):
        with pytest.raises(ValueError, match="Invalid uf_profile="):
            gerar_pbf_df(["11111111111"], seed=42, uf_profile="invalid")

    def test_invalid_uf_profile_raises_in_gerar_bpc_df(self):
        with pytest.raises(ValueError, match="Invalid uf_profile="):
            gerar_bpc_df(["11111111111"], seed=42, uf_profile="invalid")
