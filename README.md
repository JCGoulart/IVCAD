# IVCAD-CECAD — Reimplementação independente da metodologia IVCAD (IN084)

[![Python >= 3.10](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/release/python-3100/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://opensource.org/licenses/MIT)

Este projeto **não é o IVCAD oficial** nem uma distribuição da SAGICAD. Ele é
uma reimplementação independente da metodologia pública do **IN084 — Índice de
Vulnerabilidade das Famílias do Cadastro Único (IVCAD)**, adaptada às variáveis
públicas do CECAD 2.0 e às folhas públicas do PBF e do BPC.

## 📋 Ficha Técnica

| Parâmetro | Detalhe |
|-----------|---------|
| **Identificador** | IN084 |
| **Unidade de Medida** | Família |
| **Domínio / Intervalo** | \([0, 1\]\) (sendo \(0 = \text{menor vulnerabilidade}\) e \(1 = \text{maior vulnerabilidade}\)) |
| **Fonte dos Dados** | Cadastro Único |
| **Periodicidade** | Mensal |
| **Desagregação** | Municipal |
| **Metodologia oficial visada** | IVCAD v1.0.6 |
| **Sintaxe oficial** | Não pública; reconstruída a partir da documentação pública |

## 🎯 Visão Geral

O IVCAD calcula um indicador sintético que agrega 40 indicadores binários em 6 dimensões, resultando em um único índice que varia de 0 a 1. Trata-se de uma iniciativa de reprodutibilidade pública para que estados e municípios possam calcular o indicador com suas próprias bases do CECAD 2.0.

> **Escopo e limitações:** a sintaxe oficial utilizada internamente pela
> SAGICAD não está publicada. Este repositório reconstrói a metodologia pública
> do IN084 para CECAD 2.0, mas não reivindica equivalência bit a bit com o
> processamento oficial. As diferenças conhecidas de fonte, versão, universo e
> lógica estão documentadas em [`docs/adaptacoes.md`](docs/adaptacoes.md).

### Universo oficial e universo desta implementação

O IVCAD oficial é calculado para o universo definido pela versão metodológica
correspondente: famílias beneficiárias do PBF e, para famílias não
beneficiárias, cadastro atualizado em até dois anos e renda familiar per capita
de até meio salário mínimo. A versão 1.0.6 acrescenta regra específica para
famílias PBF na situação “Suspenso”.

Por padrão, este projeto calcula o índice para **todas as famílias presentes no
arquivo de entrada**. O filtro do universo oficial não é aplicado
automaticamente. Portanto, resultados comparáveis ao Observatório do Cadastro
Único exigem que o universo elegível seja preparado ou filtrado explicitamente.

A fórmula de cálculo é:

$$\mathrm{IVCAD} = \frac{\mathrm{NC} + \mathrm{DPI} + \mathrm{DCA} + \mathrm{TQA} + \mathrm{DR} + \mathrm{CH}}{6}$$

Onde cada dimensão representa uma área crítica da vulnerabilidade social.

## 📊 As 6 Dimensões e 40 Indicadores

### 1. Necessidade de Cuidados (NC) — 7 Indicadores
Avalia a sobrecarga do arranjo familiar em relação à dependência de cuidados (crianças, idosos ou pessoas com deficiência).

- **NC1:** Presença de criança de 0 a 3 anos
- **NC2:** Presença de criança de 0 a 6 anos
- **NC3:** Presença de criança de 0 a 12 anos
- **NC4:** Presença de pessoa com alguma deficiência
- **NC5:** Presença de idoso de 60 anos ou mais
- **NC6:** Metade ou menos dos membros está em idade adulta (18 a 59 anos)
- **NC7:** Metade ou menos dos membros é do sexo feminino e está em idade adulta (18 a 59 anos), possuindo membros com idade até 12 anos, com 60 anos ou mais, ou pessoa com deficiência

### 2. Desenvolvimento na Primeira Infância (DPI) — 3 Indicadores
Foca no acesso à educação infantil e nos vínculos de responsabilidade familiar para crianças de 0 a 6 anos.

- **DPI1:** Possui criança de 4 a 6 anos que não frequenta ou nunca frequentou creche/pré-escola/escola
- **DPI2:** Possui criança de 0 a 6 anos que não frequenta ou nunca frequentou creche/pré-escola/escola
- **DPI3:** Possui criança de 0 a 6 anos que não seja filho ou enteado do responsável familiar

### 3. Desenvolvimento de Crianças e Adolescentes (DCA) — 5 Indicadores
Mede violações de direitos, trabalho infantil, evasão escolar e distorção idade-série/analfabetismo na faixa de 7 a 17 anos.

- **DCA1:** Possui criança ou adolescente de 7 a 15 anos trabalhando
- **DCA2:** Possui adolescente de 15 a 17 anos fora da escola
- **DCA3:** Possui criança ou adolescente de 7 a 17 anos fora da escola
- **DCA4:** Possui criança ou adolescente de 10 a 17 anos analfabeto
- **DCA5:** Possui criança ou adolescente de 10 a 17 anos com mais de 2 anos de atraso escolar

### 4. Trabalho e Qualificação de Adultos (TQA) — 7 Indicadores
Analisa a inserção no mercado de trabalho formal/informal e o nível de escolaridade dos adultos da residência.

- **TQA1:** Presença de adulto analfabeto ou analfabeto funcional
- **TQA2:** Presença de adulto sem ensino fundamental completo
- **TQA3:** Presença de adulto sem ensino médio completo
- **TQA4:** Nenhum adulto ocupado
- **TQA5:** Nenhum adulto ocupado no setor formal
- **TQA6:** Nenhum adulto ocupado com rendimento do trabalho superior a 1 salário mínimo
- **TQA7:** Nenhum adulto ocupado com rendimento do trabalho superior a 2 salários mínimos

### 5. Disponibilidade de Recursos (DR) — 4 Indicadores
Mede o nível de fragilidade financeira e a dependência de programas de transferência de renda.

- **DR1:** Família sem renda ou benefícios socioassistenciais
- **DR2:** Família em situação de pobreza mesmo considerando benefícios socioassistenciais
- **DR3:** Família em situação de pobreza se não considerar benefício PBF (Programa Bolsa Família)
- **DR4:** Família em situação de pobreza se não considerar benefícios (PBF e BPC)

### 6. Condições Habitacionais (CH) — 14 Indicadores
Avalia a infraestrutura física do domicílio, adensamento excessivo, acesso a saneamento básico e custos com moradia.

- **CH1:** Domicílio particular improvisado ou situação de rua
- **CH2:** Densidade de mais de 3 moradores por dormitório
- **CH3:** Família despende mais de 30% de sua renda pré-PBF com aluguel
- **CH4:** Família possui despesa com aluguel
- **CH5:** Domicílio sem parede nem piso com material permanente
- **CH6:** Domicílio sem parede ou piso com material permanente
- **CH7:** Domicílio sem acesso adequado à água de rede geral de distribuição
- **CH8:** Domicílio sem acesso adequado à água
- **CH9:** Domicílio sem banheiro ou sanitário
- **CH10:** Domicílio sem esgotamento sanitário adequado
- **CH11:** Lixo não é coletado de forma direta
- **CH12:** Lixo não é coletado de forma direta ou indireta
- **CH13:** Domicílio sem acesso à eletricidade com medidor
- **CH14:** Domicílio sem acesso à eletricidade

## 🚀 Instalação e Uso

### Como instalar

```bash
pip install ivcad
```

Ou clone o repositório e instale em modo desenvolvimento:

```bash
git clone https://github.com/JCGoulart/ivcad.git
cd ivcad
pip install -e .
```

### Como usar

#### Usando a CLI

```bash
# Calcule o IVCAD a partir de um arquivo Parquet do Cadastro Único
ivcad calcular dados/familias.parquet

# Especifique saída personalizada
ivcad calcular dados/familias.parquet --saida meus_resultados.parquet

# Forneça folhas de pagamento para análise de DR (PBF e BPC)
ivcad calcular dados/familias.parquet --pbf folhas/pbf.csv --bpc folhas/bpc.csv --uf RJ

# Consulte a ajuda
ivcad --help
```

Os arquivos Parquet escritos pela CLI preservam as colunas tabulares atuais e
incluem metadados de proveniência com a versão metodológica visada, referências
do Cadastro Único, competências PBF/BPC, fontes e adaptações utilizadas.

#### Usando como biblioteca

```python
import polars as pl
from ivcad import calcular

# Carregue seus dados
df = pl.scan_parquet("dados/familias.parquet")

# Calcule o IVCAD
resultado = calcular(df)

# Ou, com folhas de pagamento para análise DR
resultado = calcular(df, pbf_lf=pbf, bpc_lf=bpc)

resultado.write_parquet("ivcad_familias.parquet")
```

### Demonstração com dados sintéticos

O repositório contém geradores de dados **100% fictícios** para que o pipeline
possa ser executado sem acesso a dados reais. Os geradores ficam em
[`synthetic/`](synthetic/) e os arquivos produzidos ficam em `synthetic_data/`,
que é ignorado pelo Git e recriado sob demanda:

```bash
python -m synthetic.generate_all \
  --output-dir synthetic_data \
  --n-familias 1000 \
  --seed 42

ivcad calcular \
  synthetic_data/cadunico/cadunico_sintetico.parquet \
  --pbf synthetic_data/pbf/pbf_sintetico_202606.csv \
  --bpc synthetic_data/bpc/bpc_sintetico_202606.csv \
  --saida synthetic_data/resultado.parquet
```

Esses dados servem para demonstração e testes de software; não são uma
amostra estatística da população e não devem ser usados para produzir
estimativas sociais.

#### Processando grandes volumes

Para bases muito grandes, recomendamos processar diretamente com Parquet:

```python
import polars as pl

# Use scan_parquet para processamento preguiçoso (streaming)
df = pl.scan_parquet("raw/cadunico.parquet")
resultado = calcular(df)
```

## 📁 Estrutura do Projeto

```
ivcad/
├── src/ivcad/
│   ├── __init__.py              # Definições do pacote
│   ├── ivcad.py                 # Lógica agregada do IVCAD
│   ├── cli.py                   # Interface de linha de comando
│   ├── mapeamento.py            # Dicionário campo → indicador
│   ├── indicadores/
│   │   ├── _comum.py            # Utilidades compartilhadas
│   │   ├── nc.py                # Necessidade de Cuidados
│   │   ├── dpi.py               # Desenvolvimento Primeira Infância
│   │   ├── dca.py               # Desenvolvimento Crianças/Adolescentes
│   │   ├── tqa.py               # Trabalho e Qualificação Adultos
│   │   ├── dr.py                # Disponibilidade de Recursos
│   │   └── ch.py                # Condições Habitacionais
│   └── indicadores/__init__.py
├── tests/                       # Testes unitários
├── references/                  # Documentação técnica
│   ├── geral.md                 # Visão geral e metodologia
│   ├── nc.md, dpi.md, ...       # Documentação por dimensão
│   └── dicionario_cadunico.csv  # Mapeamento campo → indicador
├── synthetic/                   # Geradores de dados sintéticos
├── synthetic_data/              # Saída local dos geradores (não versionada)
├── raw/                         # Dados reais locais (nunca versionados)
└── README.md                    # Este arquivo
```

## 📐 Padrões e Convenções

Todas as dimensões seguem o mesmo contrato:

1. **Entrada:** `pl.DataFrame | pl.LazyFrame`
2. **Seleção inicial:** `.select(COLUNAS_NECESSARIAS)` para projection pushdown
3. **Flags:** Sempre usar `.fill_null(False)` — null = não-vulnerável
4. **Indicadores binários:** `.any().cast(pl.Int8)` para "existe"
5. **Indicadores inexistentes:** `.any().not_().cast(pl.Int8)` para "nenhum"
6. **Índice:** `pl.sum_horizontal(indicadores) / len(indicadores)`
7. **Saída:** Int8 para binários, Float64 para índice
8. **Ordenação:** Por `d.cod_familiar_fam`

## 📚 Documentação Detalhada

- **`references/geral.md`** — Metodologia, Ficha Técnica e Visão Geral
- **`references/nc.md`**, **`dpi.md`**, **`dca.md`**, **`tqa.md`**, **`dr.md`**, **`ch.md`** — Detalhes de cada dimensão
- **`references/dicionario_cadunico.csv`** — Mapeamento campo → indicador completo
- **`references/anos_estudo.md`** — Tabela de mapeamento curso/anos de estudo
- **`src/ivcad/indicadores/_comum.py`** — Funções auxiliares e constantes

## 🔗 Fontes oficiais e fontes de dados

- [Ficha oficial IN084](https://wiki-sagi.mds.gov.br/home/DS/Cad/I/IN084)
- [Página institucional do IVCAD](https://www.gov.br/mds/pt-br/orgaos/SAGICAD/dados-e-ferramentas-informacionais/ivcad)
- [Dicionário público do CECAD](https://cecad.cidadania.gov.br/Dicionario_de_Variaveis_CECAD.pdf)
- [Downloads e dicionários do PBF/BPC](references/dados.md)
- [Matriz de conformidade e adaptações](docs/adaptacoes.md)

O objetivo é oferecer a reconstrução pública, transparente e auditável mais
fiel possível da metodologia documentada. Dados sintéticos são suficientes
para testar a lógica e o pipeline; dados reais são necessários para validar
formatos efetivos, cobertura, cruzamentos por NIS e aderência dos resultados
em produção.

## 🔬 Performance

As métricas abaixo foram obtidas localmente com uma base
(`raw/cadunico.parquet`). Essa base não faz parte do repositório e não pode ser
redistribuída por este projeto:

| Dimensão | Memória (Max RSS) | Colunas |
|-----------|-------------------|----------|
| NC | ~1.2 GB | 5 |
| DPI | ~1.1 GB | 5 |
| DCA | ~1.9 GB | 13 |
| TQA | ~2.0 GB | 14 |
| DR | ~1.2 GB | 5 |
| DR + PBF+BPC | ~3.2 GB | 5 + joins |
| **CH** | **~1.5 GB** | **14** |

O engine de streaming do Polars mantém memória sob controle mesmo com joins de CSVs de até 19M linhas.

## 🧪 Testes

```bash
# Execute a suíte completa de testes
pytest

# Execute testes específicos
pytest tests/test_nc.py
pytest tests/test_ivcad.py
```

Os testes cobrem todas as dimensões, os 40 indicadores, o CLI e o fluxo com
dados sintéticos.

## 💡 Adicionando uma Nova Dimensão

1. Crie `src/ivcad/indicadores/<sua_dim>.py` seguindo o padrão
2. Defina `COLUNAS_NECESSARIAS` e `_INDICADORES`
3. Implemente `_construir(lf)` e `calcular(df)`
4. Crie `tests/test_sua_dimensao.py` com helper `_montar(familias)`
5. Valide: `sua_dim.calcular(pl.scan_parquet('raw/cadunico.parquet'))`
6. Atualize `ivcad.py` para incluir sua dimensão no dicionário `DIMENSOES`

Consulte `ch.py` como exemplo de implementação completa.

## 📝 Notas

- **Dados externos:** As planilhas de PBF e BPC devem ser pré-processadas com `dr.carregar_pbf()` e `dr.carregar_bpc()`, respectivamente.
- **Colunas do CadÚnico:** Todos os campos são strings (`String`) — faça cast antes de operações numéricas.
- **Formato de datas:** `YYYY-MM-DD` → `.to_date("%Y-%m-%d")`
- **Arquivos grandes:** Use `pl.scan_parquet()` para processamento eficiente em modo streaming.

## 📄 Licença

O código deste projeto está licenciado sob a licença MIT — veja o arquivo
[LICENSE](LICENSE) para os termos completos. As fontes de dados externas e os
dicionários oficiais podem ter termos próprios; a licença do código não os
redistribui nem autoriza o compartilhamento de dados pessoais.

## 🔐 Dados e privacidade

O repositório público não deve conter dados reais do Cadastro Único, PBF ou
BPC. O diretório `raw/` existe apenas para uso local e está protegido pelo
`.gitignore`. Usuários devem obter autorização e seguir os termos aplicáveis
ao acessar suas próprias bases, removendo-as do workspace antes de qualquer
publicação ou compartilhamento.
