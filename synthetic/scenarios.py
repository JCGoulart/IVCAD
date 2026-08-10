"""Safe named presets for synthetic CECAD generation.

Each preset is a ``CecadConfig`` that skews the synthetic population toward
a specific vulnerability profile.  Presets are tested for valid CECAD output
**schema**, not for exact IVCAD means — indicator coverage depends on the
interaction of all 40 flags and varies with the seed.

Available presets:

``balanced``
    Default distribution.  Matches ``CecadConfig()`` exactly.

``high_vulnerability``
    More young children and elderly, larger families, higher disability and
    zero-income rates.  Tends to produce higher IVCAD scores but does NOT
    guarantee full indicator coverage for every seed.
"""

from __future__ import annotations

from synthetic.config import CecadConfig


# -- Preset definitions -----------------------------------------------------

BALANCED = CecadConfig()
"""Default balanced-distribution preset (identical to ``CecadConfig()``)."""

HIGH_VULNERABILITY = CecadConfig(
    renda_media_zero_prob=0.50,
    aluguel_zero_prob=0.55,
    deficiencia_prob=0.15,
    pbf_prob=0.60,
    sit_rua_prob=0.10,
    idade_faixas=(
        (0, 3, 0.16),
        (4, 6, 0.12),
        (7, 12, 0.14),
        (13, 17, 0.08),
        (18, 29, 0.12),
        (30, 44, 0.10),
        (45, 59, 0.08),
        (60, 74, 0.10),
        (75, 100, 0.10),
    ),
    tamanho_pesos=(
        0.05, 0.08, 0.12, 0.18, 0.18, 0.14, 0.10, 0.07, 0.04, 0.02, 0.01, 0.01,
    ),
)
"""High-vulnerability preset: more dependents, more disability, less income."""


# -- Registry ----------------------------------------------------------------


class ScenarioRegistry:
    """Named collection of safe, tested presets for CecadGenerator.

    Usage::

        from synthetic.scenarios import ScenarioRegistry
        cfg = ScenarioRegistry.get("high_vulnerability")
        df = CecadGenerator(cfg).generate(n_familias=1000, seed=42)
    """

    _presets: dict[str, CecadConfig] = {
        "balanced": BALANCED,
        "high_vulnerability": HIGH_VULNERABILITY,
    }

    @classmethod
    def get(cls, name: str) -> CecadConfig:
        """Return the preset config for *name*.

        Raises ``KeyError`` for unknown names.
        """
        return cls._presets[name]

    @classmethod
    def names(cls) -> list[str]:
        """Return the list of registered preset names."""
        return list(cls._presets.keys())
