"""Shared fixtures for synthetic data tests.

Fixtures that are used by more than one test module live here so that
split test files don't duplicate setup logic.
"""

from __future__ import annotations

import os
import tempfile

import pytest

from synthetic.synthetic_cecad import gerar_cecad
from synthetic.synthetic_pbf import gerar_pbf
from synthetic.synthetic_bpc import gerar_bpc


@pytest.fixture(scope="session")
def cecad_df():
    """Reusable session-scoped CECAD DataFrame (200 families, seed=42)."""
    return gerar_cecad(n_familias=200, seed=42)


@pytest.fixture
def pbf_bpc_files(cecad_df):
    """Create temporary PBF and BPC CSV files from the CECAD NIS set."""
    nis = list(set(cecad_df.select("p.num_nis_pessoa_atual").to_series().to_list()))
    with tempfile.TemporaryDirectory() as tmpdir:
        pbf_path = os.path.join(tmpdir, "pbf.csv")
        bpc_path = os.path.join(tmpdir, "bpc.csv")
        gerar_pbf(nis, pbf_path, seed=43)
        gerar_bpc(nis, bpc_path, seed=44)
        yield pbf_path, bpc_path
