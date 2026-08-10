"""Tests for synthetic._utils — shared RNG helpers and UF distribution tables."""

from __future__ import annotations

import numpy as np

from synthetic._utils import (
    _VALID_PROFILES,
    UF_VALUES_PBF,
    UF_PESOS_PBF,
    UF_VALUES_BPC,
    UF_PESOS_BPC,
    get_uf_distribution,
    gerar_cpf as _gerar_cpf,
    gerar_nis as _gerar_nis,
    pick as _pick,
    escolher_municipio,
)


class TestUtils:
    def test_pick_deterministic(self):
        rng = np.random.default_rng(42)
        result = _pick(rng, ["a", "b", "c"], [1.0, 2.0, 3.0])
        assert isinstance(result, str)
        assert result in ("a", "b", "c")

    def test_gerar_cpf_format(self):
        rng = np.random.default_rng(42)
        cpf = _gerar_cpf(rng)
        assert len(cpf) == 11
        assert cpf.isdigit()

    def test_gerar_nis_format(self):
        rng = np.random.default_rng(42)
        nis = _gerar_nis(rng)
        assert len(nis) == 11
        assert nis.isdigit()

    def test_escolher_municipio_sp(self):
        rng = np.random.default_rng(42)
        codigo, nome = escolher_municipio("SP", rng)
        assert codigo.isdigit()
        assert len(codigo) == 5
        assert isinstance(nome, str)
        assert len(nome) > 0


class TestUfDistributions:
    """Verify UF distribution tables are self-consistent."""

    def test_pbf_values_weights_same_length(self):
        assert len(UF_VALUES_PBF) == len(UF_PESOS_PBF)

    def test_bpc_values_weights_same_length(self):
        assert len(UF_VALUES_BPC) == len(UF_PESOS_BPC)

    def test_legacy_weights_all_positive(self):
        for weights in (UF_PESOS_PBF, UF_PESOS_BPC):
            assert all(w > 0 for w in weights)

    def test_get_uf_distribution_legacy_pbf(self):
        vals, weights = get_uf_distribution("legacy", programa="pbf")
        assert vals == UF_VALUES_PBF
        assert weights == UF_PESOS_PBF

    def test_get_uf_distribution_legacy_bpc(self):
        vals, weights = get_uf_distribution("legacy", programa="bpc")
        assert vals == UF_VALUES_BPC
        assert weights == UF_PESOS_BPC

    def test_valid_profiles_tuple(self):
        assert _VALID_PROFILES == ("legacy", "corrected")
