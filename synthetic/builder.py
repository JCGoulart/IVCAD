"""CecadGenerator — configurable synthetic CECAD data generation.

The pure distribution tables live in :mod:`synthetic.distributions`.
The ``CecadGenerator`` class uses them together with a ``CecadConfig``
instance to produce deterministic, reproducible synthetic CECAD DataFrames.

Preserving RNG call order: every helper receives the ``rng`` explicitly.
Callers control the draw sequence, so moving the tables into
:mod:`synthetic.distributions` does not alter the output for the default
seed + default config.
"""

from __future__ import annotations

import numpy as np
import polars as pl
from datetime import date

from synthetic import distributions as dist
from synthetic._utils import pick as _pick, gerar_cpf as _gerar_cpf, gerar_nis as _gerar_nis
from synthetic.config import CecadConfig

# ═══════════════════════════════════════════════════════════════════════════
# Generation helpers (pure functions — receive RNG explicitly)
# ═══════════════════════════════════════════════════════════════════════════


def _faixa_etaria(idade: int) -> str:
    """Map an integer age to an age-band key."""
    if idade <= 3:
        return "0_3"
    if idade <= 6:
        return "4_6"
    if idade <= 12:
        return "7_12"
    if idade <= 17:
        return "13_17"
    if idade <= 29:
        return "18_29"
    if idade <= 44:
        return "30_44"
    if idade <= 59:
        return "45_59"
    if idade <= 74:
        return "60_74"
    return "75_plus"


def _escolher_idade(
    rng: np.random.Generator,
    idade_faixas: tuple[tuple[int, int, float], ...],
) -> int:
    """Sample an age from the configured age-band distribution."""
    u = rng.random()
    acum = 0.0
    for lo, hi, prob in idade_faixas:
        acum += prob
        if u <= acum:
            return int(rng.integers(lo, hi + 1))
    return int(rng.integers(75, 101))


def _pick_por_idade(
    rng: np.random.Generator,
    idade: int,
    distribuicoes: dict[str, list[tuple[str, float]]],
) -> str:
    """Sample a value from a per-age-band distribution."""
    faixa = _faixa_etaria(idade)
    opcoes = distribuicoes.get(faixa, [])
    if not opcoes:
        return "1"
    vals, pesos = zip(*opcoes)
    return str(rng.choice(list(vals), p=list(pesos)))


def _calcular_nascimento(
    idade: int,
    ref_date_str: str,
    rng: np.random.Generator,
) -> str:
    """Compute a birth-date ISO string from age and reference date."""
    ref = date.fromisoformat(ref_date_str)
    nasc_ano = ref.year - idade
    mes = int(rng.integers(1, 13))
    dia = int(rng.integers(1, 29))
    try:
        nasc = date(nasc_ano, mes, dia)
    except ValueError:
        nasc = date(nasc_ano, 1, 1)
    return nasc.isoformat()


def _gerar_renda_media(rng: np.random.Generator, zero_prob: float) -> float:
    """Generate fictitious per-capita household income."""
    if rng.random() < zero_prob:
        return 0.0
    valor = float(rng.lognormal(mean=6.0, sigma=1.5))
    return max(0.0, min(valor, 15000.0))


def _gerar_aluguel(rng: np.random.Generator, renda_media: float, zero_prob: float) -> float:
    """Generate fictitious rent value."""
    if renda_media <= 0 or rng.random() < zero_prob:
        return 0.0
    return renda_media * rng.uniform(0.1, 0.5)


def _gerar_qtd_comodos(rng: np.random.Generator, qtd_pessoas: int) -> int:
    """Generate a number of bedrooms."""
    minimo = max(1, (qtd_pessoas + 2) // 3)
    return int(rng.integers(minimo, minimo + 4))


def _escolher_ano_serie(
    rng: np.random.Generator,
    curso: str,
    tabela: dict[str, list[int]],
) -> str:
    """Pick a valid year/grade for the given course."""
    opcoes = tabela.get(curso, [])
    if not opcoes:
        return ""
    return str(rng.choice(opcoes))


# ═══════════════════════════════════════════════════════════════════════════
# CecadGenerator
# ═══════════════════════════════════════════════════════════════════════════


class CecadGenerator:
    """Configurable synthetic Cadastro Único (CECAD 2.0) data generator.

    Usage::

        gen = CecadGenerator()                  # defaults
        df = gen.generate(n_familias=1000, seed=42)

        cfg = CecadConfig(renda_media_zero_prob=0.50)
        gen2 = CecadGenerator(cfg)
        df2 = gen2.generate(n_familias=500, seed=7)
    """

    def __init__(self, config: CecadConfig | None = None) -> None:
        self._config = config if config is not None else CecadConfig()

    @property
    def config(self) -> CecadConfig:
        return self._config

    def generate(self, n_familias: int = 1000, seed: int = 42) -> pl.DataFrame:
        """Generate a synthetic CECAD DataFrame (one row per person).

        Args:
            n_familias: Number of families to generate.
            seed: RNG seed for reproducibility.

        Returns:
            Polars DataFrame with all columns needed for the IVCAD pipeline.
        """
        rng = np.random.default_rng(seed)
        cfg = self._config
        linhas: list[dict[str, str]] = []

        # Pre-compute config-driven weights
        _deficiencia_pesos = [cfg.deficiencia_prob, 1.0 - cfg.deficiencia_prob]
        _pbf_pesos = [1.0 - cfg.pbf_prob, cfg.pbf_prob]
        _sit_rua_pesos = [1.0 - cfg.sit_rua_prob, cfg.sit_rua_prob]

        for fam_id in range(1, n_familias + 1):
            cod_fam = f"F{fam_id:06d}"
            n_pessoas = int(
                rng.choice(dist._TAMANHO_VALORES, p=list(cfg.tamanho_pesos))
            )

            # -- Family-level attributes ------------------------------------
            renda_media = _gerar_renda_media(rng, cfg.renda_media_zero_prob)
            marc_pbf = _pick(rng, ["0", "1"], _pbf_pesos)
            especie = _pick(rng, dist._ESPECIE_VALUES, dist._ESPECIE_PESOS)
            sit_rua_fam = _pick(rng, ["0", "1"], _sit_rua_pesos)
            qtd_pessoas = n_pessoas
            qtd_comodos = _gerar_qtd_comodos(rng, n_pessoas)
            aluguel = _gerar_aluguel(rng, renda_media, cfg.aluguel_zero_prob)
            piso = _pick(rng, dist._PISO_VALUES, dist._PISO_PESOS)
            parede = _pick(rng, dist._PAREDE_VALUES, dist._PAREDE_PESOS)
            agua = _pick(rng, dist._AGUA_VALUES, dist._AGUA_PESOS)
            banheiro = _pick(rng, dist._BANHEIRO_VALUES, dist._BANHEIRO_PESOS)
            esgoto = _pick(rng, dist._ESGOTO_VALUES, dist._ESGOTO_PESOS)
            lixo = _pick(rng, dist._LIXO_VALUES, dist._LIXO_PESOS)
            iluminacao = _pick(rng, dist._ILUMINACAO_VALUES, dist._ILUMINACAO_PESOS)
            renda_total = renda_media * qtd_pessoas

            # -- Person-level attributes ------------------------------------
            for _ in range(n_pessoas):
                idade = _escolher_idade(rng, cfg.idade_faixas)
                nasc = _calcular_nascimento(idade, cfg.ref_date, rng)
                sexo = _pick(rng, dist._SEXO_VALUES, [0.49, 0.51])
                deficiencia = _pick(
                    rng, ["1", "2"], _deficiencia_pesos,
                )
                frequenta = _pick_por_idade(
                    rng, idade, dist._FREQUENTA_ESCOLA_IDADE,
                )
                parentesco = _pick(
                    rng, dist._PARENTESCO_VALUES, dist._PARENTESCO_PESOS,
                )
                sabe_ler = _pick_por_idade(rng, idade, dist._SABE_LER_IDADE)
                trabalhou = _pick_por_idade(rng, idade, dist._TRABALHOU_IDADE)

                if trabalhou == "1":
                    afastado = _pick(rng, dist._AFASTADO_VALUES, dist._AFASTADO_PESOS)
                    principal = _pick(
                        rng, dist._PRINCIPAL_TRAB_VALUES, dist._PRINCIPAL_TRAB_PESOS,
                    )
                    fx_808 = _pick(rng, dist._FX_RENDA_VALUES, dist._FX_RENDA_PESOS)
                    fx_805 = _pick(rng, dist._FX_RENDA_VALUES, dist._FX_RENDA_PESOS)
                else:
                    afastado = "2"
                    principal = "1"
                    fx_808 = "0"
                    fx_805 = "0"

                # Current education (for those in school)
                if frequenta in ("1", "2"):
                    curso_freq = _pick(
                        rng, dist._CURSO_FREQ_VALUES, dist._CURSO_FREQ_PESOS,
                    )
                    ano_serie_freq = _escolher_ano_serie(
                        rng, curso_freq, dist._ANO_SERIE_FREQ_POR_CURSO,
                    )
                else:
                    curso_freq = ""
                    ano_serie_freq = ""

                # Past education (for those not in school)
                if frequenta in ("3", "4"):
                    curso_freqtou = _pick(
                        rng, dist._CURSO_FREQTOU_VALUES, dist._CURSO_FREQTOU_PESOS,
                    )
                    ano_serie_freqtou = _escolher_ano_serie(
                        rng, curso_freqtou, dist._ANO_SERIE_FREQTOU_POR_CURSO,
                    )
                else:
                    curso_freqtou = ""
                    ano_serie_freqtou = ""

                # Child labour (conditional)
                if idade < 16 and trabalhou == "1":
                    trab_infantil = _pick(
                        rng, dist._TRAB_INFANTIL_VALUES, dist._TRAB_INFANTIL_PESOS,
                    )
                else:
                    trab_infantil = "2"

                nis = _gerar_nis(rng)
                sit_rua_pessoa = _pick(rng, ["0", "1"], _sit_rua_pesos)

                linhas.append(
                    {
                        "d.cod_familiar_fam": cod_fam,
                        "d.ref_cad": cfg.ref_date,
                        "d.vlr_renda_media_fam": f"{renda_media:.2f}",
                        "d.vlr_renda_total_fam": f"{renda_total:.2f}",
                        "d.marc_pbf": marc_pbf,
                        "d.cod_especie_domic_fam": especie,
                        "d.marc_sit_rua": sit_rua_fam,
                        "d.qtd_pessoas_domic_fam": str(qtd_pessoas),
                        "d.qtd_comodos_dormitorio_fam": str(qtd_comodos),
                        "d.val_desp_aluguel_fam": f"{aluguel:.2f}",
                        "d.cod_material_piso_fam": piso,
                        "d.cod_material_domic_fam": parede,
                        "d.cod_abaste_agua_domic_fam": agua,
                        "d.cod_banheiro_domic_fam": banheiro,
                        "d.cod_escoa_sanitario_domic_fam": esgoto,
                        "d.cod_destino_lixo_domic_fam": lixo,
                        "d.cod_iluminacao_domic_fam": iluminacao,
                        "p.dta_nasc_pessoa": nasc,
                        "p.cod_sexo_pessoa": sexo,
                        "p.cod_deficiencia_memb": deficiencia,
                        "p.ind_frequenta_escola_memb": frequenta,
                        "p.cod_parentesco_rf_pessoa": parentesco,
                        "p.cod_sabe_ler_escrever_memb": sabe_ler,
                        "p.cod_curso_frequenta_memb": curso_freq,
                        "p.cod_ano_serie_frequenta_memb": ano_serie_freq,
                        "p.cod_curso_frequentou_pessoa_memb": curso_freqtou,
                        "p.cod_ano_serie_frequentou_memb": ano_serie_freqtou,
                        "p.ind_trabalho_infantil_pessoa": trab_infantil,
                        "p.cod_trabalhou_memb": trabalhou,
                        "p.cod_afastado_trab_memb": afastado,
                        "p.cod_principal_trab_memb": principal,
                        "p.fx_renda_individual_808": fx_808,
                        "p.fx_renda_individual_805": fx_805,
                        "p.num_nis_pessoa_atual": nis,
                        "p.marc_sit_rua": sit_rua_pessoa,
                    }
                )

        return pl.DataFrame(linhas)
