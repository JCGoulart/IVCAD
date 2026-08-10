> ⚠️ **Nota:** Este documento descreve a metodologia original da SAGICAD-MDS, construída sobre a base Caixa/DataPrev. Neste projeto, os dados vêm do Cadastro Único (CECAD). As variáveis e, em alguns casos, a lógica dos indicadores divergem. Consulte `docs/adaptacoes.md` para as correspondências e adaptações por indicador.

# Desenvolvimento de Crianças e Adolescentes (DCA) — 5 indicadores

Desenvolvimento de Crianças e Adolescentes (DCA) é uma das seis dimensões do Índice de Vulnerabilidade das Famílias do Cadastro Único (IVCAD). Seu objetivo é sinalizar possíveis situações de trabalho infantil na idade de 7 a 15 anos; dificuldades no acesso à escola de crianças e jovens de 7 a 10 anos; e situações de atraso escolar para jovens de 10 a 17 anos.

O índice sintético desta dimensão representa a proporção média de indicadores que representam uma vulnerabilidade em relação ao desenvolvimento de crianças e adolescentes.

## Variáveis

| Variável | Descrição |
|----------|-----------|
| `IDADE` | Idade em anos completos — diferença entre `d.ref_cad` e `p.dta_nasc_pessoa` |
| `p.ind_trabalho_infantil_pessoa` | Marcação de trabalho infantil (1 = Sim) |
| `p.cod_trabalhou_memb` | Pessoa trabalhou na semana passada (1 = Sim) |
| `p.cod_afastado_trab_memb` | Pessoa afastada na semana passada (1 = Sim) |
| `p.cod_principal_trab_memb` | Função principal no trabalho (10 = Estagiário, 11 = Aprendiz) |
| `p.ind_frequenta_escola_memb` | Pessoa frequenta escola (3 = Não já frequentou, 4 = Nunca frequentou) |
| `p.cod_sabe_ler_escrever_memb` | Pessoa sabe ler e escrever (2 = Não) |
| `_anos_estudo` | Anos completos de estudo — calculado por `calcular_anos_estudo()` |

## Fórmula

```
DCA = (DCA1 + DCA2 + DCA3 + DCA4 + DCA5) / 5
```

## Indicadores

### VD011 — DCA1. Possui criança ou adolescente de 7 a 15 anos trabalhando

A família recebe 1 se tiver ao menos uma pessoa menor de 16 anos com marcação de trabalho infantil (`ind_trabalho_infantil_pessoa = 1`), ou entre 10 e 13 anos que tenha trabalhado ou estava afastada do trabalho na última semana (`cod_trabalhou_memb = 1` ou `cod_trabalhou_memb = 2` e `cod_afastado_trab_memb = 1`), ou entre 14 e 15 anos que tenha trabalhado ou estava afastada e cujo trabalho não é de estagiário (`cod_principal_trab_memb ≠ 10`) nem aprendiz (`cod_principal_trab_memb ≠ 11`). Caso contrário, 0.

**Variáveis:** `IDADE`, `p.ind_trabalho_infantil_pessoa`, `p.cod_trabalhou_memb`, `p.cod_afastado_trab_memb`, `p.cod_principal_trab_memb`

### VD012 — DCA2. Possui adolescente de 15 a 17 anos fora da escola

Se a família tem alguma pessoa com `IDADE` entre 15 e 17 anos e `ind_frequenta_escola_memb` ∈ {3, 4}, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.ind_frequenta_escola_memb`

### VD013 — DCA3. Possui criança ou adolescente de 7 a 17 anos fora da escola

Se a família tem alguma pessoa com `IDADE` entre 7 e 17 anos e `ind_frequenta_escola_memb` ∈ {3, 4}, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.ind_frequenta_escola_memb`

### VD014 — DCA4. Possui criança ou adolescente de 10 a 17 anos analfabeto

Se a família tem alguma pessoa com `IDADE` entre 10 e 17 anos e `cod_sabe_ler_escrever_memb = 2`, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `p.cod_sabe_ler_escrever_memb`

### VD015 — DCA5. Possui criança ou adolescente de 10 a 17 anos com mais de 2 anos de atraso escolar

Se a família tem alguma pessoa com `IDADE` entre 10 e 17 anos e `IDADE − (7 + _anos_estudo) > 2`, o indicador é 1. Caso contrário, 0.

**Variáveis:** `IDADE`, `_anos_estudo`

## Notas de adaptação para CECAD

Nenhum. DCA não tem divergência de lógica — apenas nomenclatura de variáveis (nomes SAGICAD → nomes CECAD).
