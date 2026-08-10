"""Geradores de dados sintéticos com esquema compatível com o Cadastro Único (CECAD 2.0).

Módulos:
    synthetic_cecad — Gera dados fictícios de Cadastro Único (.parquet e .csv)
    synthetic_pbf   — Gera folha de pagamento fictícia do PBF (.csv)
    synthetic_bpc   — Gera folha de pagamento fictícia do BPC (.csv)
    generate_all    — Orquestra a geração de todos os arquivos sintéticos

API pública (recomendada):
    from synthetic.builder import CecadGenerator
    from synthetic.config import CecadConfig
    from synthetic.scenarios import ScenarioRegistry

    # Default (compatível com gerar_cecad)
    gen = CecadGenerator()
    df = gen.generate(n_familias=1000, seed=42)

    # Com preset de alta vulnerabilidade
    cfg = ScenarioRegistry.get("high_vulnerability")
    gen = CecadGenerator(cfg)
    df = gen.generate(n_familias=1000, seed=42)

    # Configuração customizada
    cfg = CecadConfig(renda_media_zero_prob=0.50, deficiencia_prob=0.15)
    gen = CecadGenerator(cfg)
    df = gen.generate(n_familias=1000, seed=42)
"""

from synthetic.builder import CecadGenerator  # noqa: F401
from synthetic.config import CecadConfig  # noqa: F401
from synthetic.scenarios import ScenarioRegistry  # noqa: F401
from synthetic.synthetic_cecad import gerar_cecad  # noqa: F401
from synthetic.synthetic_pbf import gerar_pbf, gerar_pbf_df, escrever_pbf  # noqa: F401
from synthetic.synthetic_bpc import gerar_bpc, gerar_bpc_df, escrever_bpc  # noqa: F401
