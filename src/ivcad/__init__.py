"""IVCAD — Índice de Vulnerabilidade das Famílias do Cadastro Único.

Indicador sintético (IN084) que mensura o nível de vulnerabilidade social
de cada família cadastrada no Cadastro Único, agregando 40 indicadores
binários em 6 dimensões.
"""

__version__ = "0.1.0"

from .ivcad import calcular

__all__ = ["__version__", "calcular"]
