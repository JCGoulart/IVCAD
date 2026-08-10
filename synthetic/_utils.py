"""Shared RNG utilities and geographical data for synthetic generators.

Extracted from synthetic_cecad, synthetic_pbf, and synthetic_bpc to eliminate
duplication. All functions receive an explicit RNG so callers control the
sequence of random draws — extracting to this module does not alter RNG order.
"""

from __future__ import annotations

from typing import Literal

import numpy as np

# ---------------------------------------------------------------------------
# UF distributions (PBF and BPC keep their historical tables)
# ---------------------------------------------------------------------------

# PBF keeps the duplicated RR entry (historical PBF distribution).
UF_VALUES_PBF: list[str] = [
    "SP", "MG", "RJ", "BA", "PR", "RS", "PE", "CE", "PA", "MA",
    "SC", "GO", "AM", "MT", "MS", "ES", "PB", "RN", "AL", "SE",
    "PI", "RO", "AC", "AP", "TO", "RR", "RR",
]

UF_PESOS_PBF: list[float] = [
    0.12, 0.10, 0.07, 0.07, 0.06, 0.05, 0.05, 0.05, 0.04, 0.04,
    0.04, 0.04, 0.03, 0.03, 0.03, 0.03, 0.02, 0.02, 0.02, 0.02,
    0.02, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01,
]

# BPC has a single RR entry (historical BPC distribution).
UF_VALUES_BPC: list[str] = UF_VALUES_PBF[:-1]

UF_PESOS_BPC: list[float] = UF_PESOS_PBF[:-1]

# ---------------------------------------------------------------------------
# Corrected UF profiles (DF replaces second RR in PBF; DF added to BPC)
# ---------------------------------------------------------------------------

_CORRECTED_PBF_VALUES: list[str] = UF_VALUES_PBF.copy()
_CORRECTED_PBF_VALUES[-1] = "DF"  # replace second "RR" with "DF"

# Corrected BPC: same as legacy but with DF appended (same slot weight).
_CORRECTED_BPC_VALUES: list[str] = [*UF_VALUES_BPC, "DF"]
_CORRECTED_BPC_PESOS: list[float] = [*UF_PESOS_BPC, 0.01]

# ---------------------------------------------------------------------------
# Typed profile selection
# ---------------------------------------------------------------------------

UFProfile = Literal["legacy", "corrected"]

_VALID_PROFILES: tuple[str, ...] = ("legacy", "corrected")


def get_uf_distribution(
    profile: UFProfile = "legacy",
    *,
    programa: Literal["pbf", "bpc"],
) -> tuple[list[str], list[float]]:
    """Return (UF values, UF weights) for the requested profile and programme.

    Args:
        profile: ``"legacy"`` (default) uses the historical distribution
            tables. ``"corrected"`` replaces the duplicated second ``RR``
            entry with ``DF`` in PBF and adds ``DF`` to BPC.
        programa: ``"pbf"`` or ``"bpc"`` to select the programme-specific
            distribution.

    Returns:
        A tuple of ``(values: list[str], weights: list[float])``.

    Raises:
        ValueError: If *profile* is not ``"legacy"`` or ``"corrected"``.
    """
    if profile not in _VALID_PROFILES:
        raise ValueError(
            f"Invalid uf_profile={profile!r}; expected one of {_VALID_PROFILES}"
        )
    if profile == "legacy":
        if programa == "pbf":
            return UF_VALUES_PBF, UF_PESOS_PBF
        return UF_VALUES_BPC, UF_PESOS_BPC
    # corrected
    if programa == "pbf":
        return _CORRECTED_PBF_VALUES, UF_PESOS_PBF  # same weights
    return _CORRECTED_BPC_VALUES, _CORRECTED_BPC_PESOS

MUNICIPIOS_SP: list[str] = [
    "São Paulo", "Guarulhos", "Campinas", "São Bernardo do Campo",
    "Osasco", "Santo André", "Ribeirão Preto", "Sorocaba", "Jundiaí",
    "Santos", "Mauá", "Diadema", "Carapicuíba", "Bauru", "Limeira",
]

MUNICIPIOS_MG: list[str] = [
    "Belo Horizonte", "Uberlândia", "Contagem", "Juiz de Fora",
    "Betim", "Montes Claros", "Ribeirão das Neves", "Uberaba",
    "Ipatinga", "Sete Lagoas",
]

MUNICIPIOS_RJ: list[str] = [
    "Rio de Janeiro", "São Gonçalo", "Duque de Caxias", "Nova Iguaçu",
    "Niterói", "Campos dos Goytacazes", "São João de Meriti",
    "Petrópolis", "Volta Redonda", "Magé",
]

MUNICIPIOS_GERAIS: list[str] = [
    "Salvador", "Fortaleza", "Recife", "Curitiba", "Porto Alegre",
    "Manaus", "Belém", "Goiânia", "Campo Grande", "Vitória",
    "João Pessoa", "Natal", "Maceió", "Aracaju", "Teresina",
    "Porto Velho", "Rio Branco", "Macapá", "Palmas", "Boa Vista",
]


# ---------------------------------------------------------------------------
# Shared RNG helpers
# ---------------------------------------------------------------------------


def pick(rng: np.random.Generator, values: list[str], weights: list[float]) -> str:
    """Choose a value according to weights (auto-normalised)."""
    total = sum(weights)
    norm = [w / total for w in weights]
    return str(rng.choice(values, p=norm))


def gerar_cpf(rng: np.random.Generator) -> str:
    """Generate a fictitious 11-digit CPF."""
    return "".join(rng.integers(0, 10, size=11).astype(str).tolist())


def gerar_nis(rng: np.random.Generator) -> str:
    """Generate a fictitious 11-digit NIS."""
    return "".join(rng.integers(0, 10, size=11).astype(str).tolist())


def escolher_municipio(uf: str, rng: np.random.Generator) -> tuple[str, str]:
    """Return (SIAFI code, municipality name) for the given UF."""
    codigo = rng.integers(10000, 99999)
    if uf == "SP":
        nome = rng.choice(MUNICIPIOS_SP)
    elif uf == "MG":
        nome = rng.choice(MUNICIPIOS_MG)
    elif uf == "RJ":
        nome = rng.choice(MUNICIPIOS_RJ)
    else:
        nome = rng.choice(MUNICIPIOS_GERAIS)
    return str(codigo), nome
