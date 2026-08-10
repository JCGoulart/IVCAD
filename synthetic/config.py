"""Immutable typed configuration for synthetic CECAD data generation.

    The ``CecadConfig`` dataclass holds the parameters that materially affect the
    synthetic population profile: reference date, zero probabilities, and
    high-impact distribution tables.  More detailed per-age conditional
    distributions (school attendance, sabe_ler, trabalhou, etc.) remain as
    module-level constants in :mod:`synthetic.distributions` to keep the config
    manageable.

Pure-data constants below serve as the default values for ``CecadConfig``.
They are declared here rather than inline so the generator can reference them
without duplication.
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ============================================================================
# Default distribution constants (pure data — no logic)
# ============================================================================

_IDADE_FAIXAS_DEFAULT: tuple[tuple[int, int, float], ...] = (
    (0, 3, 0.12),
    (4, 6, 0.08),
    (7, 12, 0.15),
    (13, 17, 0.07),
    (18, 29, 0.15),
    (30, 44, 0.15),
    (45, 59, 0.10),
    (60, 74, 0.08),
    (75, 100, 0.05),
)

_TAMANHO_PESOS_DEFAULT: tuple[float, ...] = (
    0.08, 0.13, 0.18, 0.22, 0.15, 0.09, 0.06, 0.04, 0.03, 0.01, 0.005, 0.005,
)


def _validate_prob(field_name: str, value: float) -> None:
    if not (0.0 <= value <= 1.0):
        raise ValueError(f"{field_name} must be in [0, 1], got {value}")


def _validate_idade_faixas(faixas: tuple[tuple[int, int, float], ...]) -> None:
    if not faixas:
        raise ValueError("idade_faixas must not be empty")
    for i, (lo, hi, prob) in enumerate(faixas):
        if lo > hi:
            raise ValueError(f"idade_faixas[{i}]: lo={lo} > hi={hi}")
        if prob < 0:
            raise ValueError(f"idade_faixas[{i}]: negative probability {prob}")


# ============================================================================
# CecadConfig
# ============================================================================


@dataclass(frozen=True)
class CecadConfig:
    """Immutable configuration for a synthetic CECAD generation run.

    All fields have defaults matching the current production distribution so
    ``CecadConfig()`` reproduces ``gerar_cecad(seed=…)`` exactly.
    """

    ref_date: str = "2026-05-08"
    """Reference date used to compute birth dates from generated ages."""

    # -- Scalar probabilities (0–1) ----------------------------------------

    renda_media_zero_prob: float = 0.35
    """Probability a family has zero per-capita income."""

    aluguel_zero_prob: float = 0.70
    """Probability a non-zero-income family has zero rent expense."""

    deficiencia_prob: float = 0.05
    """Probability a person has a registered disability."""

    pbf_prob: float = 0.40
    """Probability a family carries the PBF marker (``d.marc_pbf`` = 1)."""

    sit_rua_prob: float = 0.05
    """Probability a family/person is in street situation."""

    # -- High-impact distribution tables (tuples for hashability) -----------

    idade_faixas: tuple[tuple[int, int, float], ...] = field(
        default=_IDADE_FAIXAS_DEFAULT,
    )
    """Age-band distribution: ``((lo, hi, probability), …)``.

    Weights are auto-normalised during generation so raw probabilities
    need not sum to 1, but keeping them close to 1 aids readability.
    """

    tamanho_pesos: tuple[float, ...] = field(
        default=_TAMANHO_PESOS_DEFAULT,
    )
    """Family-size weights (12 entries for sizes 1–12, auto-normalised)."""

    # -- Validation ---------------------------------------------------------

    def __post_init__(self) -> None:
        _validate_prob("renda_media_zero_prob", self.renda_media_zero_prob)
        _validate_prob("aluguel_zero_prob", self.aluguel_zero_prob)
        _validate_prob("deficiencia_prob", self.deficiencia_prob)
        _validate_prob("pbf_prob", self.pbf_prob)
        _validate_prob("sit_rua_prob", self.sit_rua_prob)
        _validate_idade_faixas(self.idade_faixas)

        if len(self.tamanho_pesos) != 12:
            raise ValueError(
                f"tamanho_pesos must have 12 entries (family sizes 1-12), "
                f"got {len(self.tamanho_pesos)}"
            )
        if any(w < 0 for w in self.tamanho_pesos):
            raise ValueError("tamanho_pesos contains negative weight(s)")
