> ⚠️ **Nota:** Este documento descreve a metodologia original da SAGICAD-MDS, construída sobre a base Caixa/DataPrev. Neste projeto, os dados vêm do Cadastro Único (CECAD). As variáveis e, em alguns casos, a lógica dos indicadores divergem. Consulte `docs/adaptacoes.md` para as correspondências e adaptações por indicador.

# Trabalho e Qualificação de Adultos (TQA) — 7 indicadores

Trabalho e Qualificação de Adultos (TQA) é a dimensão que sinaliza situações de vulnerabilidade tanto em relação à escolaridade e qualificação dos adultos quanto à inserção no mercado de trabalho.

O índice sintético desta dimensão representa a proporção média de indicadores que sinalizam vulnerabilidades em relação à qualificação e à inserção no mercado de trabalho entre os adultos.

## Variáveis

| Variável | Descrição |
|----------|-----------|
| `IDADE` | Idade em anos completos — diferença entre `d.ref_cad` e `p.dta_nasc_pessoa` |
| `p.cod_sabe_ler_escrever_memb` | Pessoa sabe ler e escrever (2 = Não) |
| `_anos_estudo` | Anos completos de estudo — calculado por `calcular_anos_estudo()` |
| `p.cod_trabalhou_memb` | Pessoa trabalhou na semana passada (1 = Sim) |
| `p.cod_afastado_trab_memb` | Pessoa afastada na semana passada (1 = Sim) |
| `p.cod_principal_trab_memb` | Função principal no trabalho (4,6,8,10,11 = setor formal na versão 1.0.6; 9 = Empregador não é formal) |
| `fx_renda_individual_808` | Faixa de renda individual — últimos 12 meses (4 = >½ SM e ≤1 SM; 5 = >1 SM e ≤2 SM; 6–7 = >2 SM) |
| `fx_renda_individual_805` | Faixa de renda individual — último mês (mesmos thresholds) |

## Fórmula

```
TQA = (TQA1 + TQA2 + TQA3 + TQA4 + TQA5 + TQA6 + TQA7) / 7
```

## Indicadores

### VD016 — TQA1. Presença de adulto analfabeto ou analfabeto funcional

Se a família tem alguma pessoa com `IDADE` entre 18 e 59 anos e (`cod_sabe_ler_escrever_memb = 2` ou `_anos_estudo ≤ 3`), o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.cod_sabe_ler_escrever_memb`, `_anos_estudo`

### VD017 — TQA2. Presença de adulto sem ensino fundamental completo

Se a família tem alguma pessoa com `IDADE` entre 18 e 59 anos e `_anos_estudo < 8`, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `_anos_estudo`

### VD018 — TQA3. Presença de adulto sem ensino médio completo

Se a família tem alguma pessoa com `IDADE` entre 18 e 59 anos e `_anos_estudo < 11`, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `_anos_estudo`

### VD019 — TQA4. Nenhum adulto ocupado

Se nenhum membro da família com `IDADE` entre 18 e 59 anos trabalhou na semana anterior ou estava afastado do trabalho (`cod_trabalhou_memb = 1` ou `cod_trabalhou_memb = 2` e `cod_afastado_trab_memb = 1`), o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.cod_trabalhou_memb`, `p.cod_afastado_trab_memb`

### VD020 — TQA5. Nenhum adulto ocupado no setor formal

Se nenhum membro da família com `IDADE` entre 18 e 59 anos estiver ocupado no setor formal (empregado com CTPS, trabalhador doméstico com CTPS, militar/servidor público, estagiário ou aprendiz), o indicador é 1. Na versão oficial 1.0.6, `9 = Empregador` não é considerado setor formal. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.cod_trabalhou_memb`, `p.cod_afastado_trab_memb`, `p.cod_principal_trab_memb`

### VD021 — TQA6. Nenhum adulto ocupado com rendimento ≥ 1 salário mínimo

Se nenhum membro da família com `IDADE` entre 18 e 59 anos e renda ocupada tiver faixa de renda ≥ 4 (≥ 1 SM), o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.cod_trabalhou_memb`, `p.cod_afastado_trab_memb`, `fx_renda_individual_808`, `fx_renda_individual_805`

> **Nota:** A renda é calculada como `min(fx_renda_individual_808, fx_renda_individual_805)` — a abordagem por faixas categóricas é uma simplificação necessária porque a base CECAD não disponibiliza valores absolutos de renda individual.

### VD022 — TQA7. Nenhum adulto ocupado com rendimento ≥ 2 salários mínimos

Se nenhum membro da família com `IDADE` entre 18 e 59 anos e renda ocupada tiver faixa de renda ≥ 5 (≥ 2 SM), o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.cod_trabalhou_memb`, `p.cod_afastado_trab_memb`, `fx_renda_individual_808`, `fx_renda_individual_805`

> **Nota:** Mesma abordagem por faixas categóricas de TQA6. Ver `docs/adaptacoes.md` para detalhes.

## Notas de adaptação para CECAD

TQA6 e TQA7 usam faixas categóricas de renda (`fx_renda_individual_808` e `fx_renda_individual_805`) em vez dos valores absolutos de renda (`VL_RENDA_BRUTA_12_MESES_MEMB` e `VL_REMUNER_EMPREGO_MEMB`) da base SAGICAD. Isso é uma limitação conhecida: a precisão do threshold de salário mínimo depende da granularidade das faixas na base CECAD. Ver `docs/adaptacoes.md` para detalhes.
