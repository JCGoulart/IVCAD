"""Pure distribution data tables for the synthetic CECAD generator.

These are static lookup tables (values + weights) with no logic. They are
consumed by :mod:`synthetic.builder` to draw deterministic synthetic data.
Preserving the values here keeps RNG call order unchanged: every consumer
draws with an explicit ``rng`` in the same sequence as before extraction.
"""

# Family size values (indices 1-12)
_TAMANHO_VALORES: list[int] = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]

# Household type
_ESPECIE_VALUES: list[str] = ["1", "2", "3"]
_ESPECIE_PESOS: list[float] = [0.70, 0.20, 0.10]

# Sex
_SEXO_VALUES: list[str] = ["1", "2"]

# School attendance by age band
_FREQUENTA_ESCOLA_IDADE: dict[str, list[tuple[str, float]]] = {
    "0_3":   [("1", 0.03), ("2", 0.02), ("3", 0.10), ("4", 0.85)],
    "4_6":   [("1", 0.25), ("2", 0.15), ("3", 0.25), ("4", 0.35)],
    "7_12":  [("1", 0.55), ("2", 0.15), ("3", 0.15), ("4", 0.15)],
    "13_17": [("1", 0.45), ("2", 0.15), ("3", 0.25), ("4", 0.15)],
    "18_29": [("1", 0.02), ("2", 0.01), ("3", 0.55), ("4", 0.42)],
    "30_44": [("1", 0.01), ("2", 0.01), ("3", 0.60), ("4", 0.38)],
    "45_59": [("1", 0.01), ("2", 0.01), ("3", 0.55), ("4", 0.43)],
    "60_74": [("1", 0.01), ("2", 0.01), ("3", 0.50), ("4", 0.48)],
    "75_plus": [("1", 0.00), ("2", 0.00), ("3", 0.40), ("4", 0.60)],
}

# Relationship to household head
_PARENTESCO_VALUES: list[str] = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"]
_PARENTESCO_PESOS: list[float] = [0.35, 0.25, 0.20, 0.03, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.05]

# Literacy by age band
_SABE_LER_IDADE: dict[str, list[tuple[str, float]]] = {
    "0_3":   [("1", 0.05), ("2", 0.95)],
    "4_6":   [("1", 0.30), ("2", 0.70)],
    "7_12":  [("1", 0.85), ("2", 0.15)],
    "13_17": [("1", 0.92), ("2", 0.08)],
    "18_29": [("1", 0.90), ("2", 0.10)],
    "30_44": [("1", 0.88), ("2", 0.12)],
    "45_59": [("1", 0.82), ("2", 0.18)],
    "60_74": [("1", 0.75), ("2", 0.25)],
    "75_plus": [("1", 0.60), ("2", 0.40)],
}

# Work status by age band
_TRABALHOU_IDADE: dict[str, list[tuple[str, float]]] = {
    "0_3":   [("1", 0.00), ("2", 1.00)],
    "4_6":   [("1", 0.00), ("2", 1.00)],
    "7_12":  [("1", 0.02), ("2", 0.98)],
    "13_17": [("1", 0.08), ("2", 0.92)],
    "18_29": [("1", 0.40), ("2", 0.60)],
    "30_44": [("1", 0.38), ("2", 0.62)],
    "45_59": [("1", 0.30), ("2", 0.70)],
    "60_74": [("1", 0.08), ("2", 0.92)],
    "75_plus": [("1", 0.02), ("2", 0.98)],
}

# Temporary leave from work (conditional on trabalhou==1)
_AFASTADO_VALUES: list[str] = ["1", "2"]
_AFASTADO_PESOS: list[float] = [0.15, 0.85]

# Main job type
_PRINCIPAL_TRAB_VALUES: list[str] = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"]
_PRINCIPAL_TRAB_PESOS: list[float] = [0.10, 0.10, 0.35, 0.12, 0.03, 0.08, 0.02, 0.05, 0.05, 0.03, 0.07]

# Individual income band
_FX_RENDA_VALUES: list[str] = ["0", "1", "2", "3", "4", "5", "6", "7"]
_FX_RENDA_PESOS: list[float] = [0.35, 0.20, 0.18, 0.12, 0.06, 0.04, 0.03, 0.02]

# Current course (for those attending school)
_CURSO_FREQ_VALUES: list[str] = [
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14",
]
_CURSO_FREQ_PESOS: list[float] = [
    0.02, 0.03, 0.03, 0.10, 0.35, 0.08, 0.08, 0.05, 0.01, 0.01, 0.05, 0.02, 0.05, 0.04,
]

# Year/grade by current course
_ANO_SERIE_FREQ_POR_CURSO: dict[str, list[int]] = {
    "1": [], "2": [], "3": [],
    "4": [1, 2, 3, 4, 5, 6, 7, 8],
    "5": [1, 2, 3, 4, 5, 6, 7, 8, 9],
    "6": [1, 2, 3, 4, 5, 6, 7, 8, 9],
    "7": [1, 2, 3, 4],
    "8": [1, 2, 3, 4],
    "9": [], "10": [], "11": [],
    "12": [1, 2, 3],
    "13": [], "14": [],
}

# Past course (for those not attending)
_CURSO_FREQTOU_VALUES: list[str] = [
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15",
]
_CURSO_FREQTOU_PESOS: list[float] = [
    0.03, 0.04, 0.05, 0.10, 0.20, 0.08, 0.04, 0.06, 0.03, 0.05, 0.05, 0.04, 0.08, 0.04, 0.05,
]

# Year/grade by past course
_ANO_SERIE_FREQTOU_POR_CURSO: dict[str, list[int]] = {
    "1": [], "2": [], "3": [],
    "4": [1, 2, 3, 4],
    "5": [1, 2, 3, 4, 5, 6, 7, 8, 9],
    "6": [1, 2, 3, 4, 5, 6, 7, 8, 9],
    "7": [1, 2, 3, 4],
    "8": [1, 2, 3, 4],
    "9": [], "10": [], "11": [],
    "12": [1, 2, 3],
    "13": [], "14": [], "15": [],
}

# Child labour (conditional on idade < 16 and trabalhou==1)
_TRAB_INFANTIL_VALUES: list[str] = ["1", "2"]
_TRAB_INFANTIL_PESOS: list[float] = [0.15, 0.85]

# Housing
_PISO_VALUES: list[str] = ["1", "2", "3", "4", "5", "6", "7"]
_PISO_PESOS: list[float] = [0.40, 0.25, 0.10, 0.05, 0.05, 0.05, 0.10]

_PAREDE_VALUES: list[str] = ["1", "2", "3", "4", "5", "6", "7", "8"]
_PAREDE_PESOS: list[float] = [0.45, 0.15, 0.10, 0.10, 0.05, 0.05, 0.05, 0.05]

_AGUA_VALUES: list[str] = ["1", "2", "3", "4"]
_AGUA_PESOS: list[float] = [0.70, 0.15, 0.10, 0.05]

_BANHEIRO_VALUES: list[str] = ["1", "2"]
_BANHEIRO_PESOS: list[float] = [0.78, 0.22]

_ESGOTO_VALUES: list[str] = ["1", "2", "3", "4", "5", "6"]
_ESGOTO_PESOS: list[float] = [0.55, 0.15, 0.10, 0.08, 0.08, 0.04]

_LIXO_VALUES: list[str] = ["1", "2", "3", "4", "5", "6"]
_LIXO_PESOS: list[float] = [0.65, 0.12, 0.10, 0.05, 0.05, 0.03]

_ILUMINACAO_VALUES: list[str] = ["1", "2", "3", "4", "5", "6"]
_ILUMINACAO_PESOS: list[float] = [0.75, 0.10, 0.05, 0.03, 0.04, 0.03]
