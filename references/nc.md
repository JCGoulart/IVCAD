> ⚠️ **Nota:** Este documento descreve a metodologia original da SAGICAD-MDS, construída sobre a base Caixa/DataPrev. Neste projeto, os dados vêm do Cadastro Único (CECAD). As variáveis e, em alguns casos, a lógica dos indicadores divergem. Consulte `docs/adaptacoes.md` para as correspondências e adaptações por indicador.

# Necessidade de Cuidados (NC) — 7 indicadores

Necessidade de Cuidados (NC), uma das seis dimensões do Índice de Vulnerabilidade das Famílias do Cadastro Único (IVCAD), busca identificar famílias com maiores grupos vulneráveis — crianças, pessoas com deficiência e idosos — contrapondo à capacidade da família de cuidar dessas pessoas, a partir da identificação de pessoas adultas que potencialmente poderiam realizar esse cuidado.

O índice sintético desta dimensão representa a proporção média de indicadores que representam uma necessidade de cuidado.

## Variáveis

| Variável | Descrição |
|----------|-----------|
| `IDADE` | Idade em anos completos — diferença entre `d.ref_cad` e `p.dta_nasc_pessoa` |
| `p.cod_deficiencia_memb` | Pessoa tem deficiência (1 = Sim) |
| `p.cod_sexo_pessoa` | Sexo da pessoa (2 = Feminino) |

## Fórmula

```
NC = (NC1 + NC2 + NC3 + NC4 + NC5 + NC6 + NC7) / 7
```

## Indicadores

### VD001 — NC1. Presença de criança de 0 a 3 anos

Se existe alguma pessoa na família com `IDADE` ≤ 3, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`

### VD002 — NC2. Presença de criança de 0 a 6 anos

Se existe alguma pessoa na família com `IDADE` ≤ 6, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`

### VD003 — NC3. Presença de criança de 0 a 12 anos

Se existe alguma pessoa na família com `IDADE` ≤ 12, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`

### VD004 — NC4. Presença de pessoa com deficiência

Se a família tem algum membro com `p.cod_deficiencia_memb = 1`, o indicador é 1. Caso contrário, 0.

**Variáveis:** `p.cod_deficiencia_memb`

### VD005 — NC5. Presença de idoso de 60 anos ou mais

Se existe alguma pessoa na família com `IDADE` ≥ 60, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`

### VD006 — NC6. Metade ou menos dos membros em idade adulta (18–59 anos)

Se a proporção de membros com `IDADE` entre 18 e 59 for ≤ 50% do total de membros da família, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`

### VD007 — NC7. Metade ou menos dos membros femininos adultos, com dependência de cuidados

Se a família tem ao menos um membro com `IDADE` ≤ 12, ou `IDADE` ≥ 60, ou deficiência (`cod_deficiencia_memb = 1`), **e** a proporção de mulheres adultas (`cod_sexo_pessoa = 2`, `IDADE` entre 18 e 59) for ≤ 50% do total de membros, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.cod_sexo_pessoa`, `p.cod_deficiencia_memb`

## Notas de adaptação para CECAD

Nenhum. NC não tem divergência de lógica — apenas nomenclatura de variáveis (nomes SAGICAD → nomes CECAD).
