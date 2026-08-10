> ⚠️ **Nota:** Este documento descreve a metodologia original da SAGICAD-MDS, construída sobre a base Caixa/DataPrev. Neste projeto, os dados vêm do Cadastro Único (CECAD). As variáveis e, em alguns casos, a lógica dos indicadores divergem. Consulte `docs/adaptacoes.md` para as correspondências e adaptações por indicador.

# Disponibilidade de Recursos (DR) — 4 indicadores

Disponibilidade de Recursos (DR) é a dimensão que busca dar luz à situação de famílias com poucos recursos financeiros ou com pouca capacidade de gerar recursos financeiros.

O índice sintético desta dimensão representa a proporção média de indicadores que sinalizam vulnerabilidades em relação à disponibilidade de recursos financeiros.

## Variáveis

| Variável | Descrição |
|----------|-----------|
| `d.vlr_renda_media_fam` | Renda familiar per capita (exclui PBF, inclui BPC) |
| `d.vlr_renda_total_fam` | Renda total da família |
| `d.marc_pbf` | Família beneficiária do PBF (0 = Não, 1 = Sim) |
| `p.num_nis_pessoa_atual` | NIS da pessoa (usado para join com folhas de pagamento) |
| `_pbf_valor` | Total de PBF recebido pela pessoa (calculado a partir do CSV do Portal da Transparência) |
| `_bpc_valor` | Total de BPC recebido pela pessoa (calculado a partir do CSV do Portal da Transparência) |

> **Nota:** Os indicadores DR2 e DR4 dependem de dados externos (CSVs do PBF e BPC do Portal da Transparência). Sem esses CSVs, DR2 e DR4 assumem valor 0. Consulte `references/dados.md` e `docs/adaptacoes.md` para as fontes e adaptações de dados.

## Fórmula

```
DR = (DR1 + DR2 + DR3 + DR4) / 4
```

## Indicadores

### VD023 — DR1. Família sem renda ou benefícios socioassistenciais

Se a família não tem PBF (`marc_pbf = 0`) e sua renda total (`vlr_renda_total_fam`) é zero, o indicador é 1. Caso contrário, 0.

**Variáveis:** `d.vlr_renda_total_fam`, `d.marc_pbf`

### VD024 — DR2. Família em situação de pobreza mesmo considerando benefícios socioassistenciais

Se a renda per capita incluindo PBF (`_pbf_valor / n_membros + vlr_renda_media_fam`) for ≤ R$ 218,00, o indicador é 1. Caso contrário, 0.

**Variáveis:** `d.vlr_renda_media_fam`, `p.num_nis_pessoa_atual`, `_pbf_valor`

### VD025 — DR3. Família em situação de pobreza se não considerar benefício PBF

Se a renda per capita sem PBF (`vlr_renda_media_fam`) for ≤ R$ 218,00, o indicador é 1. Caso contrário, 0.

**Variáveis:** `d.vlr_renda_media_fam`

### VD026 — DR4. Família em situação de pobreza se não considerar benefícios (PBF e BPC)

Se a renda per capita ajustada sem BPC (`vlr_renda_media_fam − _bpc_valor / n_membros`) for ≤ R$ 218,00, o indicador é 1. Caso contrário, 0.

**Variáveis:** `d.vlr_renda_media_fam`, `p.num_nis_pessoa_atual`, `_bpc_valor`

## Notas de adaptação para CECAD

A principal divergência é a **fonte dos dados externos**. O SAGICAD-MDS tinha acesso a sistemas internos do Governo Federal (PBF) e à base DataPrev (BPC). Este projeto utiliza os CSVs do Portal da Transparência, que são a única fonte acessível a técnicos municipais sem vínculo institucional especial.

A lógica de cálculo é equivalente, mas a implementação difere:
- **PBF:** O CSV do Portal da Transparência (`NovoBolsaFamilia.csv`) é carregado via `dr.carregar_pbf()` e agregado por NIS.
- **BPC:** O CSV do Portal da Transparência (`BPC.csv`) é carregado via `dr.carregar_bpc()` e agregado por NIS. O BPC é resolvido pelo NIS do beneficiário direto ou, quando ausente, pelo NIS do representante legal.
