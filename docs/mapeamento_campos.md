# Mapeamento de Campos — IVCAD

Cada indicador do IVCAD é calculado a partir de uma ou mais colunas do
Cadastro Único (CECAD 2.0). Este documento lista o mapeamento exato,
extraído da source of truth em `src/ivcad/mapeamento.py`.

> **Nota:** As colunas de código (`d.cod_*`, `p.cod_*`, `d.marc_*`,
> `p.marc_*`, `p.ind_*`) podem ser `String` ou inteiro — o IVCAD normaliza
> automaticamente. Datas devem estar no formato `YYYY-MM-DD`.

## Legenda

- `d.*` — colunas de família (repetem-se para todos os membros)
- `p.*` — colunas de pessoa (variam por membro)
- Colunas internas (criadas pelo pipeline): `_idade`, `_anos_estudo`,
  `_ref_cad_date`, `_dta_nasc_date`

## Mapeamento

### NC — Necessidade de Cuidados (7 indicadores)

| Indicador | Campo(s) | Regra |
|-----------|----------|-------|
| NC1 | `d.cod_familiar_fam`, `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se existir membro com idade entre 0 e 3 anos; caso contrário, 0. |
| NC2 | `d.cod_familiar_fam`, `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se existir membro com idade entre 0 e 6 anos; caso contrário, 0. |
| NC3 | `d.cod_familiar_fam`, `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se existir membro com idade entre 0 e 12 anos. |
| NC4 | `p.cod_deficiencia_memb` | 1 se existir pessoa com deficiência (`cod_deficiencia_memb = 1`). |
| NC5 | `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se existir membro com 60 anos ou mais. |
| NC6 | `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se a proporção de membros de 18 a 59 anos for ≤ 50% do total de membros. |
| NC7 | `d.ref_cad`, `p.dta_nasc_pessoa`, `p.cod_sexo_pessoa`, `p.cod_deficiencia_memb` | 1 se houver membro com idade ≤ 12, ≥ 60, ou com deficiência **e** a proporção de mulheres adultas (18-59) for ≤ 50%. |

### DPI — Desenvolvimento na Primeira Infância (3 indicadores)

| Indicador | Campo(s) | Regra |
|-----------|----------|-------|
| DPI1 | `d.ref_cad`, `p.dta_nasc_pessoa`, `p.ind_frequenta_escola_memb` | 1 se existir criança de 4 a 6 anos fora da escola (`ind_frequenta_escola_memb` ∈ {3, 4}). |
| DPI2 | `d.ref_cad`, `p.dta_nasc_pessoa`, `p.ind_frequenta_escola_memb` | 1 se existir criança de 0 a 6 anos fora da escola (`ind_frequenta_escola_memb` ∈ {3, 4}). |
| DPI3 | `d.ref_cad`, `p.dta_nasc_pessoa`, `p.cod_parentesco_rf_pessoa` | 1 se existir criança de 0 a 6 anos que não seja filho (`cod_parentesco_rf_pessoa = 3`) nem enteado (`cod_parentesco_rf_pessoa = 4`) do responsável familiar. |

### DCA — Desenvolvimento de Crianças e Adolescentes (5 indicadores)

| Indicador | Campo(s) | Regra |
|-----------|----------|-------|
| DCA1 | `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se existir criança/adolescente de 7 a 15 anos trabalhando (marcação de trabalho infantil ou 10-13 anos que trabalharam/estiveram afastados na semana anterior, ou 14-15 anos que trabalharam/estiveram afastados e não são estagiário nem aprendiz). |
| DCA2 | `d.ref_cad`, `p.dta_nasc_pessoa`, `p.ind_frequenta_escola_memb` | 1 se existir adolescente de 15 a 17 anos fora da escola (`ind_frequenta_escola_memb` ∈ {3, 4}). |
| DCA3 | `d.ref_cad`, `p.dta_nasc_pessoa`, `p.ind_frequenta_escola_memb` | 1 se existir pessoa de 7 a 17 anos fora da escola (`ind_frequenta_escola_memb` ∈ {3, 4}). |
| DCA4 | `d.ref_cad`, `p.dta_nasc_pessoa`, `p.cod_sabe_ler_escrever_memb` | 1 se existir pessoa de 10 a 17 anos analfabeta (`cod_sabe_ler_escrever_memb = 2`). |
| DCA5 | `d.ref_cad`, `p.dta_nasc_pessoa`, `p.cod_curso_frequenta_memb`, `p.cod_ano_serie_frequenta_memb`, `p.cod_curso_frequentou_pessoa_memb`, `p.cod_ano_serie_frequentou_memb`, `p.cod_sabe_ler_escrever_memb` | 1 se existir pessoa de 10 a 17 anos com mais de 2 anos de defasagem escolar (idade − 7 − anos_de_estudo > 2). |

### TQA — Trabalho e Qualificação de Adultos (7 indicadores)

| Indicador | Campo(s) | Regra |
|-----------|----------|-------|
| TQA1 | `d.ref_cad`, `p.dta_nasc_pessoa`, `p.cod_sabe_ler_escrever_memb` | 1 se existir adulto (18-59 anos) analfabeto (`cod_sabe_ler_escrever_memb = 2`) ou analfabeto funcional (`_anos_estudo` ≤ 3). |
| TQA2 | `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se existir adulto (18-59 anos) sem ensino fundamental completo (`_anos_estudo` < 8). |
| TQA3 | `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se existir adulto (18-59 anos) sem ensino médio completo (`_anos_estudo` < 11). |
| TQA4 | `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se nenhum adulto (18-59 anos) estiver ocupado (não trabalhou na semana anterior e não estava afastado por motivo de doença, falta voluntária, licença, férias ou outro). |
| TQA5 | `d.ref_cad`, `p.dta_nasc_pessoa`, `p.cod_trabalhou_memb`, `p.cod_afastado_trab_memb`, `p.cod_principal_trab_memb` | 1 se nenhum adulto ocupado estiver no setor formal. Na versão 1.0.6, empregador (`9`) não é considerado formal; permanecem empregado com CTPS, trabalhador doméstico com CTPS, militar/servidor público, estagiário e aprendiz. |
| TQA6 | `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se nenhum adulto ocupado tiver rendimento do trabalho superior a 1 salário mínimo. |
| TQA7 | `d.ref_cad`, `p.dta_nasc_pessoa` | 1 se nenhum adulto ocupado tiver rendimento do trabalho superior a 2 salários mínimos. |

### DR — Disponibilidade de Recursos (4 indicadores)

| Indicador | Campo(s) | Regra |
|-----------|----------|-------|
| DR1 | `d.vlr_renda_total_fam`, `d.marc_pbf` | 1 se a família não tiver PBF e sua renda total for zero. |
| DR2 | `d.vlr_renda_media_fam`, `p.num_nis_pessoa_atual` | 1 se a renda per capita, incluindo PBF, estiver na linha de pobreza (≤ R$ 218,00). |
| DR3 | `d.vlr_renda_media_fam` | 1 se a renda per capita estiver na linha de pobreza sem considerar PBF. |
| DR4 | `d.vlr_renda_media_fam`, `p.num_nis_pessoa_atual` | 1 se a renda per capita ajustada sem BPC estiver na linha de pobreza (≤ R$ 218,00). |

> **Nota sobre DR:** Os indicadores DR2 e DR4 dependem de dados externos
> (folhas de pagamento do PBF e BPC). Veja `references/dr.md` para a
> metodologia original e `src/ivcad/indicadores/dr.py` para a implementação
> deste projeto, que utiliza CSVs do Portal da Transparência via
> `dr.carregar_pbf()` e `dr.carregar_bpc()`.

### CH — Condições Habitacionais (14 indicadores)

| Indicador | Campo(s) | Regra |
|-----------|----------|-------|
| CH1 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua` | 1 se domicílio particular improvisado (`cod_especie_domic_fam = 2`) OU família em situação de rua (`marc_sit_rua = 1`). |
| CH2 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.qtd_pessoas_domic_fam`, `d.qtd_comodos_dormitorio_fam` | Regra I: se coletivo (`cod_especie_domic_fam = 3`) → 0. Regra II: se improvisado ou situação de rua → 1. Regra III: se `qtd_pessoas_domic_fam / qtd_comodos_dormitorio_fam > 3` → 1; caso contrário 0. |
| CH3 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.val_desp_aluguel_fam`, `d.vlr_renda_media_fam`, `d.qtd_pessoas_domic_fam` | 1 se improvisado ou situação de rua; caso contrário, se renda familiar total for zero ou aluguel > 30% da renda familiar total → 1. |
| CH4 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.val_desp_aluguel_fam`, `d.vlr_renda_media_fam` | 1 se improvisado ou situação de rua; caso contrário, se renda per capita for zero ou despesa com aluguel > 0 → 1. |
| CH5 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_material_piso_fam`, `d.cod_material_domic_fam` | 1 se improvisado ou situação de rua; caso contrário, para domicílio permanente, piso em {1,3,7} (Terra, Cimento, Outro) **e** parede em {5,6,7,8} (Taipa não revestida, Madeira aproveitada, Palha, Outro) → 1. |
| CH6 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_material_piso_fam`, `d.cod_material_domic_fam` | 1 se improvisado ou situação de rua; caso contrário, para domicílio permanente, piso em {1,3,7} **ou** parede em {5,6,7,8} → 1. |
| CH7 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_abaste_agua_domic_fam` | 1 se improvisado/rua ou se abastecimento for Poço/nascente (2), Cisterna (3) ou Outra (4); caso contrário 0. |
| CH8 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_abaste_agua_domic_fam` | 1 se improvisado/rua ou se abastecimento for Outra (4); caso contrário 0. |
| CH9 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_banheiro_domic_fam` | 1 se improvisado/rua ou se `cod_banheiro_domic_fam = 2` (Não); caso contrário 0. |
| CH10 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_banheiro_domic_fam`, `d.cod_escoa_sanitario_domic_fam` | 1 se improvisado/rua ou se houver banheiro e escoamento for Fossa rudimentar (3), Vala a céu aberto (4), Direto para rio/lago/mar (5) ou Outra (6); caso contrário 0. |
| CH11 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_destino_lixo_domic_fam` | 1 se improvisado/rua ou se destino do lixo for Coletado indiretamente (2), Queimado/enterrado (3), Jogado em terreno baldio/logradouro (4), Jogado em rio/mar (5) ou Outro (6); caso contrário 0. |
| CH12 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_destino_lixo_domic_fam` | 1 se improvisado/rua ou se destino do lixo for Queimado/enterrado (3), Jogado em terreno baldio/logradouro (4), Jogado em rio/mar (5) ou Outro (6); caso contrário 0. |
| CH13 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_iluminacao_domic_fam` | 1 se improvisado/rua ou se iluminação for Elétrica sem medidor (3), Óleo/querosene/gás (4), Vela (5) ou Outra (6); caso contrário 0. |
| CH14 | `d.cod_especie_domic_fam`, `d.marc_sit_rua`, `p.marc_sit_rua`, `d.cod_iluminacao_domic_fam` | 1 se improvisado/rua ou se iluminação for Óleo/querosene/gás (4), Vela (5) ou Outra (6); caso contrário 0. |
