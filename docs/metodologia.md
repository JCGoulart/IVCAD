# Metodologia pública do IVCAD (IN084) e sua reimplementação para CECAD

> Este documento descreve a metodologia pública do IN084 e como ela é
> reimplementada neste projeto. O repositório não é a implementação oficial da
> SAGICAD e não possui acesso à sintaxe interna oficial, que não é pública.

## Identidade, versão e escopo

- **Indicador de referência:** IN084 — Índice de Vulnerabilidade das Famílias
  do Cadastro Único (IVCAD).
- **Responsável pela metodologia oficial:** DMA/SAGICAD/MDS.
- **Versão oficial visada neste projeto:** 1.0.6. A ficha oficial registra a
  data dessa versão como `XX/XX/2026`; este projeto não inventa uma data.
- **Implementação:** independente, adaptada às variáveis públicas do CECAD 2.0
  e às folhas públicas do PBF/BPC.
- **Sintaxe oficial:** não pública. As regras abaixo são uma reconstrução
  auditável baseada nas fichas, dicionários e adaptações documentadas.

O universo oficial não corresponde necessariamente a todas as famílias de uma
extração CECAD: inclui famílias beneficiárias do PBF e, para não beneficiárias,
cadastro atualizado em até dois anos e renda per capita de até meio salário
mínimo. A versão 1.0.6 também registra regra específica para beneficiárias PBF
na situação “Suspenso”. O `ivcad.calcular()` deste projeto **não aplica esse
filtro** e calcula todas as famílias recebidas; essa divergência de escopo deve
ser considerada antes de comparar resultados oficiais.

## Visão Geral

O **Índice de Vulnerabilidade das Famílias do Cadastro Único (IVCAD)** é um
indicador sintético que mensura o nível de vulnerabilidade social de cada
família cadastrada no Cadastro Único.

| Parâmetro | Detalhe |
|-----------|---------|
| **Identificador** | IN084 |
| **Unidade de Medida** | Família |
| **Domínio** | [0, 1] (0 = menor vulnerabilidade, 1 = maior vulnerabilidade) |
| **Fonte** | Cadastro Único |
| **Periodicidade** | Mensal |
| **Desagregação** | Municipal |

## Cálculo

O IVCAD opera em lógica binária agregada em dois níveis:

1. **Indicadores binários:** Cada um dos 40 indicadores recebe 1 (vulnerabilidade
   presente) ou 0 (ausente).
2. **Índice por dimensão:** Média aritmética simples dos indicadores da dimensão.
3. **IVCAD:** Média aritmética dos 6 índices dimensionais.

```
IVCAD = (NC + DPI + DCA + TQA + DR + CH) / 6
```

## Dimensões e Indicadores

### 1. Necessidade de Cuidados (NC) — 7 indicadores

| Código | Descrição |
|--------|-----------|
| NC1 | Presença de criança de 0 a 3 anos |
| NC2 | Presença de criança de 0 a 6 anos |
| NC3 | Presença de criança de 0 a 12 anos |
| NC4 | Presença de pessoa com alguma deficiência |
| NC5 | Presença de idoso de 60 anos ou mais |
| NC6 | Metade ou menos dos membros está em idade adulta (18 a 59 anos) |
| NC7 | Metade ou menos dos membros é do sexo feminino e está em idade adulta (18 a 59 anos) e possuem membros com idade até 12 anos, com 60 anos ou mais, ou pessoa com deficiência |

### 2. Desenvolvimento na Primeira Infância (DPI) — 3 indicadores

| Código | Descrição |
|--------|-----------|
| DPI1 | Possui criança de 4 a 6 anos que não frequenta ou nunca frequentou creche/pré-escola/escola |
| DPI2 | Possui criança de 0 a 6 anos que não frequenta ou nunca frequentou creche/pré-escola/escola |
| DPI3 | Possui criança de 0 a 6 anos que não seja filho ou enteado do responsável familiar |

### 3. Desenvolvimento de Crianças e Adolescentes (DCA) — 5 indicadores

| Código | Descrição |
|--------|-----------|
| DCA1 | Possui criança ou adolescente de 7 a 15 anos trabalhando |
| DCA2 | Possui adolescente de 15 a 17 anos fora da escola |
| DCA3 | Possui criança ou adolescente de 7 a 17 anos fora da escola |
| DCA4 | Possui criança ou adolescente de 10 a 17 anos analfabeto |
| DCA5 | Possui criança ou adolescente de 10 a 17 anos com mais de 2 anos de atraso escolar |

### 4. Trabalho e Qualificação de Adultos (TQA) — 7 indicadores

| Código | Descrição |
|--------|-----------|
| TQA1 | Presença de adulto analfabeto ou analfabeto funcional |
| TQA2 | Presença de adulto sem ensino fundamental completo |
| TQA3 | Presença de adulto sem ensino médio completo |
| TQA4 | Nenhum adulto ocupado |
| TQA5 | Nenhum adulto ocupado no setor formal |
| TQA6 | Nenhum adulto ocupado com rendimento do trabalho superior a 1 salário mínimo |
| TQA7 | Nenhum adulto ocupado com rendimento do trabalho superior a 2 salários mínimos |

### 5. Disponibilidade de Recursos (DR) — 4 indicadores

| Código | Descrição |
|--------|-----------|
| DR1 | Família sem renda ou benefícios socioassistenciais |
| DR2 | Família em situação de pobreza mesmo considerando benefícios socioassistenciais |
| DR3 | Família em situação de pobreza se não considerar benefício PBF |
| DR4 | Família em situação de pobreza se não considerar benefícios (PBF e BPC) |

### 6. Condições Habitacionais (CH) — 14 indicadores

| Código | Descrição |
|--------|-----------|
| CH1 | Domicílio particular improvisado ou situação de rua |
| CH2 | Densidade de mais de 3 moradores por dormitório |
| CH3 | Família despende mais de 30% de sua renda pré-PBF com aluguel |
| CH4 | Família possui despesa com aluguel |
| CH5 | Domicílio sem parede nem piso com material permanente |
| CH6 | Domicílio sem parede ou piso com material permanente |
| CH7 | Domicílio sem acesso adequado à água de rede geral de distribuição |
| CH8 | Domicílio sem acesso adequado à água |
| CH9 | Domicílio sem banheiro ou sanitário |
| CH10 | Domicílio sem esgotamento sanitário adequado |
| CH11 | Lixo não é coletado de forma direta |
| CH12 | Lixo não é coletado de forma direta ou indireta |
| CH13 | Domicílio sem acesso à eletricidade com medidor |
| CH14 | Domicílio sem acesso à eletricidade |
