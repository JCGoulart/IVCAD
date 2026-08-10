> ⚠️ **Nota:** Este documento descreve a metodologia original da SAGICAD-MDS, construída sobre a base Caixa/DataPrev. Neste projeto, os dados vêm do Cadastro Único (CECAD). As variáveis e, em alguns casos, a lógica dos indicadores divergem. Consulte `docs/adaptacoes.md` para as correspondências e adaptações por indicador.

# Desenvolvimento na Primeira Infância (DPI) — 3 indicadores

Desenvolvimento na Primeira infância (DPI), uma das seis dimensões do Índice de Vulnerabilidade das Famílias do Cadastro Único (IVCAD), busca sinalizar como as crianças de 0 a 6 anos estão vulneráveis em relação ao acesso a creches/pré-escolas e apontar uma necessidade de um possível acompanhamento mais estreito pela assistência social devido ao fato delas não residirem com mães nem pais.

O índice sintético desta dimensão representa a proporção média de indicadores que representam uma vulnerabilidade em relação ao desenvolvimento na primeira infância.

## Variáveis

| Variável | Descrição |
|----------|-----------|
| `IDADE` | Idade em anos completos — diferença entre `d.ref_cad` e `p.dta_nasc_pessoa` |
| `p.ind_frequenta_escola_memb` | Pessoa frequenta escola (1 = Sim pública, 2 = Sim particular, 3 = Não já frequentou, 4 = Nunca frequentou) |
| `p.cod_parentesco_rf_pessoa` | Relação de parentesco com o responsável familiar (3 = Filho, 4 = Enteado) |

## Fórmula

```
DPI = (DPI1 + DPI2 + DPI3) / 3
```

## Indicadores

### VD008 — DPI1. Possui criança de 4 a 6 anos que não frequenta ou nunca frequentou creche/pré-escola/escola

Se a família tem alguma pessoa com `IDADE` entre 4 e 6 anos e `ind_frequenta_escola_memb` ∈ {3, 4} (não frequenta ou nunca frequentou), o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.ind_frequenta_escola_memb`

### VD009 — DPI2. Possui criança de 0 a 6 anos que não frequenta ou nunca frequentou creche/pré-escola/escola

Se a família tem alguma pessoa com `IDADE` entre 0 e 6 anos e `ind_frequenta_escola_memb` ∈ {3, 4}, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.ind_frequenta_escola_memb`

### VD010 — DPI3. Possui criança de 0 a 6 anos que não seja filho ou enteado do responsável familiar

Se a família tem alguma pessoa com `IDADE` entre 0 e 6 anos e `cod_parentesco_rf_pessoa` ∉ {3, 4} (não é filho nem enteado), o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.cod_parentesco_rf_pessoa`

## Notas de adaptação para CECAD

Nenhum. DPI não tem divergência de lógica — apenas nomenclatura de variáveis.
