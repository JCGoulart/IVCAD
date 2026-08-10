> ⚠️ **Nota:** Este documento descreve a metodologia original da SAGICAD-MDS, construída sobre a base Caixa/DataPrev. Neste projeto, os dados vêm do Cadastro Único (CECAD). As variáveis e, em alguns casos, a lógica dos indicadores divergem. Consulte `docs/adaptacoes.md` para as correspondências e adaptações por indicador.

# Condições Habitacionais (CH) — 14 indicadores

Condições Habitacionais (CH) tem por objetivo sinalizar famílias em situação de vulnerabilidade em diferentes aspectos da moradia, incluindo indicadores de déficit habitacional, de abrigabilidade e de acesso a serviços.

O índice sintético desta dimensão representa a proporção média de indicadores que sinalizam vulnerabilidades em relação às condições habitacionais.

## Variáveis

| Variável | Descrição |
|----------|-----------|
| `d.cod_especie_domic_fam` | Espécie do domicílio (1 = particular permanente, 2 = improvisado, 3 = coletivo) |
| `d.marc_sit_rua` / `p.marc_sit_rua` | Marcação de situação de rua na base CECAD |
| `d.qtd_pessoas_domic_fam` | Quantidade de pessoas no domicílio |
| `d.qtd_comodos_dormitorio_fam` | Quantidade de cômodos que servem de dormitório |
| `d.val_desp_aluguel_fam` | Valor de despesa com aluguel |
| `d.vlr_renda_media_fam` | Renda familiar per capita (sem PBF) |
| `d.cod_material_piso_fam` | Material predominante no piso |
| `d.cod_material_domic_fam` | Material predominante nas paredes |
| `d.cod_abaste_agua_domic_fam` | Forma de abastecimento de água |
| `d.cod_banheiro_domic_fam` | Existência de banheiro/sanitário |
| `d.cod_escoa_sanitario_domic_fam` | Forma de escoamento sanitário |
| `d.cod_destino_lixo_domic_fam` | Forma de coleta de lixo |
| `d.cod_iluminacao_domic_fam` | Tipo de iluminação |

> **Nota sobre situação de rua:** No SAGICAD-MDS, a situação de rua era construída a partir de `IN_FORMULARIO_SUP2_FAM` (formulário suplementar 2), `CO_LOCAL_DOMIC_FAM` nulo e tabela `TB_PESSOA_INDICE_12`. A base CECAD não possui o formulário suplementar 2. Neste projeto, a situação de rua é identificada diretamente por `d.marc_sit_rua` e `p.marc_sit_rua`. Ver `docs/adaptacoes.md` para detalhes.

## Fórmula

```
CH = (CH1 + CH2 + CH3 + CH4 + CH5 + CH6 + CH7 + CH8 + CH9 + CH10 + CH11 + CH12 + CH13 + CH14) / 14
```

## Indicadores

### VD027 — CH1. Domicílio particular improvisado ou situação de rua

1 se `cod_especie_domic_fam = 2` (improvisado) OU `marc_sit_rua = 1` (situação de rua). Caso contrário, 0.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`

### VD028 — CH2. Densidade de mais de 3 moradores por dormitório

Regra I: se `cod_especie_domic_fam = 3` (coletivo) → CH2 = 0.
Regra II: se improvisado ou situação de rua → CH2 = 1.
Regra III (quando não se aplica I nem II): se `qtd_pessoas_domic_fam / qtd_comodos_dormitorio_fam > 3` → CH2 = 1; caso contrário 0.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.qtd_pessoas_domic_fam`, `d.qtd_comodos_dormitorio_fam`

### VD029 — CH3. Família despende mais de 30% de sua renda pré-PBF com aluguel

1 se improvisado ou situação de rua; caso contrário, se a renda familiar total (`vlr_renda_media_fam × qtd_pessoas`) for zero ou se o aluguel > 30% da renda familiar total → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.val_desp_aluguel_fam`, `d.vlr_renda_media_fam`, `d.qtd_pessoas_domic_fam`

### VD030 — CH4. Família possui despesa com aluguel

1 se improvisado ou situação de rua; caso contrário, se `vlr_renda_media_fam = 0` ou `val_desp_aluguel_fam > 0` → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.val_desp_aluguel_fam`, `d.vlr_renda_media_fam`

### VD031 — CH5. Domicílio sem parede nem piso com material permanente

1 se improvisado ou situação de rua; caso contrário, para domicílio permanente, se piso em {1,3,7} (Terra, Cimento, Outro) **e** parede em {5,6,7,8} (Taipa não revestida, Madeira aproveitada, Palha, Outro) → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_material_piso_fam`, `d.cod_material_domic_fam`

### VD032 — CH6. Domicílio sem parede ou piso com material permanente

1 se improvisado ou situação de rua; caso contrário, para domicílio permanente, se piso em {1,3,7} **ou** parede em {5,6,7,8} → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_material_piso_fam`, `d.cod_material_domic_fam`

### VD033 — CH7. Domicílio sem acesso adequado à água de rede geral de distribuição

1 se improvisado ou situação de rua; caso contrário, se abastecimento for Poço/nascente (2), Cisterna (3) ou Outra (4) → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_abaste_agua_domic_fam`

### VD034 — CH8. Domicílio sem acesso adequado à água

1 se improvisado ou situação de rua; caso contrário, se abastecimento for Outra (4) → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_abaste_agua_domic_fam`

### VD035 — CH9. Domicílio sem banheiro ou sanitário

1 se improvisado ou situação de rua; caso contrário, se `cod_banheiro_domic_fam = 2` (Não) → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_banheiro_domic_fam`

### VD036 — CH10. Domicílio sem esgotamento sanitário adequado

1 se improvisado ou situação de rua; caso contrário, se houver banheiro e o escoamento for Fossa rudimentar (3), Vala a céu aberto (4), Direto para rio/lago/mar (5) ou Outra (6) → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_banheiro_domic_fam`, `d.cod_escoa_sanitario_domic_fam`

### VD037 — CH11. Lixo não é coletado de forma direta

1 se improvisado ou situação de rua; caso contrário, se o destino do lixo for Coletado indiretamente (2), Queimado/enterrado (3), Jogado em terreno baldio/logradouro (4), Jogado em rio/mar (5) ou Outro (6) → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_destino_lixo_domic_fam`

### VD038 — CH12. Lixo não é coletado de forma direta ou indireta

1 se improvisado ou situação de rua; caso contrário, se o destino do lixo for Queimado/enterrado (3), Jogado em terreno baldio/logradouro (4), Jogado em rio/mar (5) ou Outro (6) → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_destino_lixo_domic_fam`

### VD039 — CH13. Domicílio sem acesso à eletricidade com medidor

1 se improvisado ou situação de rua; caso contrário, se iluminação for Elétrica sem medidor (3), Óleo/querosene/gás (4), Vela (5) ou Outra (6) → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_iluminacao_domic_fam`

### VD040 — CH14. Domicílio sem acesso à eletricidade

1 se improvisado ou situação de rua; caso contrário, se iluminação for Óleo/querosene/gás (4), Vela (5) ou Outra (6) → 1.

**Variáveis:** `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_iluminacao_domic_fam`

## Notas de adaptação para CECAD

A divergência mais significativa em CH é a **identificação de situação de rua**. A base SAGICAD usava `IN_FORMULARIO_SUP2_FAM` (formulário suplementar 2) para construir a variável `SIT_RUA`, o que não existe na base CECAD. Este projeto utiliza `d.marc_sit_rua` e `p.marc_sit_rua` como substitutos. Ver `docs/adaptacoes.md` para detalhes.
