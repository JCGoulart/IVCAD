# Dados sintéticos

Este diretório contém apenas **geradores de dados fictícios** para demonstrar
e testar o pipeline do IVCAD. Os dados gerados não representam a população
real, não devem ser usados para estimativas estatísticas e não possuem vínculo
com pessoas beneficiárias.

## Gerar uma base demonstrativa

Na raiz do projeto, execute:

```bash
python -m synthetic.generate_all --output-dir synthetic_data --n-familias 1000 --seed 42
```

O comando cria, em `synthetic_data/`:

- uma base CECAD sintética em Parquet e CSV;
- uma folha PBF sintética;
- uma folha BPC sintética.

O diretório de saída é ignorado pelo Git e pode ser recriado a qualquer
momento. Os geradores são versionados para que a demonstração seja
reprodutível.

Depois, o pipeline completo pode ser executado com:

```bash
ivcad calcular \
  synthetic_data/cadunico/cadunico_sintetico.parquet \
  --pbf synthetic_data/pbf/pbf_sintetico_202606.csv \
  --bpc synthetic_data/bpc/bpc_sintetico_202606.csv \
  --saida synthetic_data/resultado.parquet
```

## API programática

A partir da versão 0.1.0, os geradores oferecem uma API tipada e configurável:

```python
from synthetic import CecadGenerator, CecadConfig, ScenarioRegistry

# Padrão (compatível com versões anteriores)
gen = CecadGenerator()
df = gen.generate(n_familias=1000, seed=42)

# Configuração customizada
cfg = CecadConfig(renda_media_zero_prob=0.50, deficiencia_prob=0.15)
gen = CecadGenerator(cfg)
df = gen.generate(n_familias=500, seed=7)

# Presets
cfg = ScenarioRegistry.get("high_vulnerability")
gen = CecadGenerator(cfg)
df = gen.generate(n_familias=1000, seed=42)
```

### APIs de compatibilidade

As funções ``gerar_cecad()``, ``gerar_pbf()`` e ``gerar_bpc()`` continuam
disponíveis com as mesmas assinaturas para compatibilidade retroativa.

### APIs PBF/BPC com DataFrame

```python
from synthetic import gerar_pbf_df, escrever_pbf

df = gerar_pbf_df(["12345678901", "98765432109"], seed=42)
escrever_pbf(df, "pbf_sintetico.csv")
```

## Presets disponíveis

| Nome | Descrição |
|------|-----------|
| ``balanced`` | Distribuição padrão (default) |
| ``high_vulnerability`` | Mais dependentes, mais deficiência, menos renda |

## Perfis de distribuição de UF (PBF e BPC)

Os geradores de folhas PBF e BPC suportam dois perfis de distribuição de UF,
selecionados via o argumento nomeado ``uf_profile``:

| Perfil | Descrição |
|--------|-----------|
| ``legacy`` (padrão) | Usa as tabelas históricas de distribuição de UF. PBF contém ``RR`` duplicado; BPC contém um único ``RR`` e **não** contém ``DF``. |
| ``corrected`` | Substitui a segunda entrada ``RR`` do PBF por ``DF`` (mesmo peso 0.01) e adiciona ``DF`` à distribuição do BPC com o mesmo peso 0.01. |

**O perfil ``legacy`` é o padrão e preserva o comportamento existente.**
O perfil ``corrected`` é estritamente opt-in.

Uso:

```python
from synthetic.synthetic_pbf import gerar_pbf_df

# Legacy (padrão, comportamento histórico)
df = gerar_pbf_df(nis_lista, seed=42)  # uf_profile="legacy"

# Corrigido (opt-in)
df = gerar_pbf_df(nis_lista, seed=42, uf_profile="corrected")
```

Na CLI:

```bash
python -m synthetic.generate_all --n-familias 1000 --uf-profile corrected
```

Perfis inválidos levantam ``ValueError``.

## Comportamento com lista de NIS vazia

Quando ``nis_lista`` é uma sequência vazia (``[]``), os geradores PBF e BPC
produzem um CSV **válido apenas com cabeçalho** (header-only):

- ``gerar_pbf_df([], seed=...)`` retorna um DataFrame com ``height == 0`` e
  todas as colunas do esquema oficial.
- ``gerar_bpc_df([], seed=...)`` retorna um DataFrame com ``height == 0`` e
  todas as colunas do esquema oficial.
- ``escrever_pbf()`` / ``escrever_bpc()`` escrevem um CSV com a linha de
  cabeçalho e zero linhas de dados.
- ``gerar_pbf([], caminho, ...)`` / ``gerar_bpc([], caminho, ...)`` produzem
  um arquivo CSV header-only no disco.

Este contrato é intencional e documentado: consumidores que leem o CSV
resultante com ``pl.scan_csv`` obterão um DataFrame vazio com o esquema
correto, o que é consistente com o comportamento do Polars e seguro para
joins no pipeline IVCAD.

## Arquitetura

```
synthetic/
├── __init__.py          # Exporta API pública
├── _utils.py            # Helpers RNG compartilhados (pick, CPF, NIS, municípios)
├── config.py            # CecadConfig — dataclass imutável com validação
├── builder.py           # CecadGenerator — geração configurável
├── scenarios.py         # ScenarioRegistry — presets nomeados
├── synthetic_cecad.py   # Wrapper de compatibilidade → gerar_cecad()
├── synthetic_pbf.py     # gerar_pbf() / gerar_pbf_df() / escrever_pbf()
├── synthetic_bpc.py     # gerar_bpc() / gerar_bpc_df() / escrever_bpc()
├── generate_all.py      # Orquestrador CLI
└── README.md            # Este arquivo
```

Nunca coloque dados reais do Cadastro Único ou folhas de pagamento reais
neste diretório ou no repositório público.
