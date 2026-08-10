# Adaptações e matriz de conformidade — SAGICAD-MDS → CECAD 2.0

> **Propósito:** Documentar as divergências entre a metodologia
> original do IVCAD (construída pela SAGICAD-MDS sobre a base
> Caixa/DataPrev) e a implementação deste projeto (base CECAD 2.0).
>
> O objetivo é garantir **reprodutibilidade pública**: qualquer técnico de
> estado ou município que tenha acesso aos dados do Cadastro Único
> (CECAD) deve conseguir reconstruir a lógica documentada e reproduzir o
> resultado desta implementação, sem necessidade da base DataPrev ou de acesso
> direto ao governo federal. Isso não garante equivalência bit a bit com a
> sintaxe oficial, que não é pública.

## Referência e legenda

Esta implementação visa a metodologia pública do **IVCAD v1.0.6**. A ficha
oficial registra a data dessa versão como `XX/XX/2026`; a data não é inferida
neste projeto.

| Status | Significado |
|---|---|
| **Equivalente documentado** | A variável CECAD e a regra pública permitem reproduzir a condição sem adaptação conhecida. |
| **Adaptado** | A implementação usa variável, fonte ou representação diferente da original. |
| **Fonte externa pública** | O indicador depende de PBF/BPC do Portal da Transparência. |
| **Escopo divergente** | O cálculo atual não aplica uma restrição de universo usada pelo oficial. |

## Matriz de conformidade por dimensão

| Dimensão/indicadores | Status | Implementação CECAD 2.0 | Diferença ou evidência a validar |
|---|---|---|---|
| NC1–NC6 | Equivalente documentado | Idade, deficiência e composição familiar | Validar preenchimento e fronteiras de idade na base efetiva. |
| NC7 | Equivalente documentado | Sexo, idade adulta e presença de dependentes | Redação deve ser comparada com a versão oficial visada. |
| DPI1–DPI3 | Equivalente documentado | Frequência escolar e parentesco CECAD | Validar códigos e nulos efetivos. |
| DCA1 | Equivalente documentado | Trabalho infantil e trabalho declarado | A ficha oficial registra alteração na versão 1.0.2; confirmar a regra visada. |
| DCA2–DCA5 | Equivalente documentado | Escola, alfabetização e `anos_estudo` | `anos_estudo` é reconstruído a partir dos códigos documentados. |
| TQA1–TQA4 | Equivalente documentado | Escolaridade, ocupação e situação de trabalho | Depende da semântica efetiva dos códigos CECAD. |
| TQA5 | Adaptado por versão | Códigos formais `{4, 6, 8, 10, 11}` | Na v1.0.6, `9 = Empregador` deixou de ser formal; a data oficial está incompleta. |
| TQA6–TQA7 | Adaptado | `min(fx_renda_individual_808, fx_renda_individual_805)` | CECAD fornece faixas, não os valores absolutos da fonte original. |
| DR1 | Adaptado | Renda total e `d.marc_pbf` | A fonte/representação do benefício difere da institucional. |
| DR2 | Fonte externa pública | Renda per capita + folha PBF por NIS | Portal da Transparência substitui fonte institucional; a ficha registra alteração em 1.0.4. |
| DR3 | Equivalente documentado | Renda per capita sem PBF | Depende do significado efetivo de `d.vlr_renda_media_fam`. |
| DR4 | Fonte externa pública | Renda per capita abatida da folha BPC por NIS | Portal da Transparência substitui DataPrev; fallback de representante legal é adaptação. |
| CH1–CH14 | Adaptado | `d.marc_sit_rua`/`p.marc_sit_rua` e códigos habitacionais CECAD | A situação de rua não é construída pelas tabelas/formulários institucionais originais. |
| Universo do índice | Escopo divergente | Todas as famílias fornecidas ao `calcular()` | O filtro oficial de PBF, atualização cadastral, renda e situação “Suspenso” não é aplicado automaticamente. |

As seções seguintes preservam o detalhamento por dimensão e a justificativa
das substituições de fonte.

---

## Visão geral das divergências

| Aspecto | SAGICAD-MDS (original) | Este projeto (CECAD) |
|---|---|---|
| **Base do Cadastro Único** | Caixa/DataPrev (requer solicitação formal à equipe do Cadastro Único municipal) | CECAD (base construída exclusivamente a partir do Dicionário Público de Dados internos do CECAD) |
| **Folha de pagamento PBF** | Sistema interno do Governo Federal (folha de pagamento) | CSV do Portal da Transparência (`NovoBolsaFamilia.csv`) |
| **Folha de pagamento BPC** | DataPrev (base massiva do Governo Federal) | CSV do Portal da Transparência (`BPC.csv`) |
| **Identificação de situação de rua** | `IN_FORMULARIO_SUP2_FAM` (formulário suplementar 2) + `CO_LOCAL_DOMIC_FAM` nulo + tabela `TB_PESSOA_INDICE_12` | `d.marc_sit_rua` / `p.marc_sit_rua` (marcação direta na base CECAD) |
| **Nomes de colunas** | Nomes SAGICAD (ex.: `DT_NASC_PESSOA`, `CO_DEFICIENCIA_MEMB`) | Nomes CECAD (ex.: `p.dta_nasc_pessoa`, `p.cod_deficiencia_memb`) |
| **Renda (TQA6/TQA7)** | `VL_RENDA_BRUTA_12_MESES_MEMB` / `VL_REMUNER_EMPREGO_MEMB` (valores absolutos) | Faixas categóricas `fx_renda_individual_808` / `fx_renda_individual_805` (thresholds de SM já codificados) |
| **DR (BPC)** | `VL_RENDA_APOSENT_MEMB` + base massiva do BPC | CSV do Portal da Transparência via `dr.carregar_bpc()` |

---

## Divergências por dimensão

### NC — Necessidade de Cuidados

| Indicador | Divergência | Impacto |
|---|---|---|
| NC1–NC5 | Nomes de variáveis diferentes (`DT_NASC_PESSOA` → `p.dta_nasc_pessoa`; `CO_DEFICIENCIA_MEMB` → `p.cod_deficiencia_memb`) | **Nenhum.** A lógica é idêntica; apenas o nome da coluna muda. |
| NC6 | Idem | **Nenhum.** |
| NC7 | Idem (`CO_SEXO_PESSOA` → `p.cod_sexo_pessoa`) | **Nenhum.** |

**Resumo:** NC não tem divergência de lógica. Apenas nomenclatura.

---

### DPI — Desenvolvimento na Primeira Infância

| Indicador | Divergência | Impacto |
|---|---|---|
| DPI1–DPI2 | `IN_FREQUENTA_ESCOLA_MEMB` → `p.ind_frequenta_escola_memb` | **Nenhum.** Mesma lógica, mesmo domínio de valores (1–4). |
| DPI3 | `CO_PARENTESCO_RF_PESSOA` → `p.cod_parentesco_rf_pessoa` | **Nenhum.** Mesma lógica (3 = filho, 4 = enteado). |

**Resumo:** DPI não tem divergência de lógica. Apenas nomenclatura.

---

### DCA — Desenvolvimento de Crianças e Adolescentes

| Indicador | Divergência | Impacto |
|---|---|---|
| DCA1 | `IN_TRABALHO_INFANTIL_PESSOA` → `p.ind_trabalho_infantil_pessoa`; `CO_TRABALHOU_SEMANA_MEMB` → `p.cod_trabalhou_memb`; `CO_AFASTADO_TRAB_MEMB` → `p.cod_afastado_trab_memb`; `CO_PRINCIPAL_TRAB_MEMB` → `p.cod_principal_trab_memb` | **Nenhum.** Mesma lógica, mesmo domínio de valores. |
| DCA2–DCA3 | `IN_FREQUENTA_ESCOLA_MEMB` → `p.ind_frequenta_escola_memb` | **Nenhum.** |
| DCA4 | `CO_SABE_LER_ESCREVER_MEMB` → `p.cod_sabe_ler_escrever_memb` | **Nenhum.** |
| DCA5 | Usa `ANOS_ESTUDO` em ambos. As variáveis de entrada para o cálculo de `_anos_estudo` usam nomes CECAD (`cod_curso_frequenta_memb`, `cod_ano_serie_frequenta_memb`, etc.) | **Nenhum.** O algoritmo VD048 é o mesmo. |

**Resumo:** DCA não tem divergência de lógica. Apenas nomenclatura.

---

### TQA — Trabalho e Qualificação de Adultos

| Indicador | Divergência | Impacto |
|---|---|---|
| TQA1 | `CO_SABE_LER_ESCREVER_MEMB` → `p.cod_sabe_ler_escrever_memb` | **Nenhum.** |
| TQA2–TQA3 | Usa `ANOS_ESTUDO`. Mesmo algoritmo VD048. | **Nenhum.** |
| TQA4–TQA5 | `CO_TRABALHOU_SEMANA_MEMB` → `p.cod_trabalhou_memb`; `CO_AFASTADO_TRAB_MEMB` → `p.cod_afastado_trab_memb`; `CO_PRINCIPAL_TRAB_MEMB` → `p.cod_principal_trab_memb` | **Nenhum.** |
| TQA6–TQA7 | **Divergência significativa.** SAGICAD usava `VL_RENDA_BRUTA_12_MESES_MEMB` e `VL_REMUNER_EMPREGO_MEMB` (valores absolutos de renda). Este projeto usa as faixas categóricas `fx_renda_individual_808` e `fx_renda_individual_805`, que já codificam os thresholds de salário mínimo (faixa 4 = >½ SM e ≤1 SM; faixa 5 = >1 SM e ≤2 SM; faixas 6–7 = >2 SM). | **Método de cálculo diferente, mas resultado equivalente.** A abordagem por faixas categóricas é uma simplificação necessária porque a base CECAD não disponibiliza os valores absolutos de renda individual. A lógica é conservadora: usa o menor valor entre as duas faixas (808 e 805) para determinar o threshold. |

**Detalhes de TQA6/TQA7 neste projeto:**

- `fx_renda_individual_808`: faixa de renda dos últimos 12 meses (faixa 4 = renda ≥ ½ SM e ≤ 1 SM; faixa 5 = ≥ 1 SM e ≤ 2 SM; faixas 6–7 = ≥ 2 SM).
- `fx_renda_individual_805`: faixa de renda do último mês (mesmos thresholds).
- Renda efetiva usada = `min(fx_renda_individual_808, fx_renda_individual_805)`.
- TQA6: `renda >= 4` (≥ 1 SM). TQA7: `renda >= 5` (≥ 2 SM).

---

### DR — Disponibilidade de Recursos

| Indicador | Divergência | Impacto |
|---|---|---|
| DR1 | SAGICAD usava `VL_BENEFICIO` (sistema interno do Governo Federal para PBF) + `VL_RENDA_MEDIA_FAM`. Este projeto usa `d.marc_pbf` (marcação de beneficiário PBF na base CECAD) + `d.vlr_renda_total_fam`. | **Lógica equivalente, fonte de dados diferente.** `d.marc_pbf` é uma coluna da base CECAD que indica se a família é beneficiária do PBF (0 = Não, 1 = Sim). |
| DR2 | SAGICAD somava `VL_BENEFICIO / n_membros + VL_RENDA_MEDIA_FAM`. Este projeto soma `_pbf_total / n_membros + vlr_renda_media_fam`, onde `_pbf_total` vem do CSV do Portal da Transparência. | **Lógica equivalente, fonte de dados diferente.** |
| DR3 | SAGICAD usava `VL_RENDA_MEDIA_FAM` (já exclui PBF). Este projeto usa o mesmo campo `d.vlr_renda_media_fam`. | **Nenhum.** |
| DR4 | SAGICAD usava `VL_RENDA_APOSENT_MEMB` + base massiva do BPC do Dataprev para construir `BPC_A_RETIRAR_PES`. Este projeto usa `dr.carregar_bpc()` com o CSV do Portal da Transparência. | **Lógica equivalente, fonte de dados diferente.** O CSV do BPC contém NIS e valor da parcela; o join é feito por NIS, assim como na abordagem original. |

**Nota sobre DR:** A principal divergência é a **fonte dos dados externos**. O SAGICAD-MDS tinha acesso a sistemas internos do Governo Federal (PBF) e à base DataPrev (BPC). Este projeto utiliza os CSVs do Portal da Transparência, que são a única fonte acessível a técnicos municipais sem vínculo institucional especial.

---

### CH — Condições Habitacionais

| Indicador | Divergência | Impacto |
|---|---|---|
| CH1–CH14 (todos) | **Divergência crítica.** SAGICAD construía `SIT_RUA` a partir de `IN_FORMULARIO_SUP2_FAM = 1` (formulário suplementar 2) + `CO_LOCAL_DOMIC_FAM` nulo + tabela `TB_PESSOA_INDICE_12`. Este projeto **não possui** o formulário suplementar 2 na base CECAD. Usa `d.marc_sit_rua` e `p.marc_sit_rua` como substitutos. | **Lógica diferente para identificar situação de rua.** A abordagem do SAGICAD é específica para a base DataPrev, que inclui o formulário suplementar 2. A base CECAD não tem esse formulário. O uso de `marc_sit_rua` é a adaptação necessária: é a variável mais próxima disponível na base CECAD para identificar famílias em situação de rua. |

**Detalhes da adaptação CH:**

- Na base SAGICAD, `SIT_RUA = 1` exigia três condições simultâneas (formulário sup2 + local nulo + tabela índice 12).
- Neste projeto, `rua_ou_improvisado = (cod_especie_domic_fam = 2) OR (marc_sit_rua = 1)`.
- A lógica de `marc_sit_rua` é uma marcação binária direta na base CECAD, sem necessidade de construir a variável a partir de múltiplas condições.
- **Implicação:** Famílias em situação de rua podem ser identificadas de forma mais direta, mas a cobertura pode diferir da base SAGICAD (a marcação `marc_sit_rua` pode não capturar todos os casos que o formulário suplementar 2 capturava).

---

## Resumo de impactos

| Dimensão | Divergência de lógica? | Divergência de nomenclatura? | Divergência de fonte de dados? |
|---|---|---|---|
| NC | Não | Sim | Não |
| DPI | Não | Sim | Não |
| DCA | Não | Sim | Não |
| TQA | Parcial (TQA6/TQA7: faixas categóricas vs. valores absolutos) | Sim | Não |
| DR | Não (lógica equivalente) | Sim | Sim (PBF/BPC CSVs vs. sistemas internos do Governo Federal/DataPrev) |
| CH | Sim (identificação de rua) | Sim | Não |

---

## O que isso significa para reprodutibilidade

1. **NC, DPI, DCA** — São diretamente reproduzíveis com a base CECAD. Não há adaptação de lógica.
2. **TQA6/TQA7** — Usam faixas categóricas em vez de valores absolutos de renda. Isso é uma **limitação conhecida**: a precisão do threshold de salário mínimo depende da granularidade das faixas na base CECAD.
3. **DR** — Requer os CSVs do PBF e BPC do Portal da Transparência como entrada adicional. Sem esses CSVs, DR1, DR2 e DR4 não podem ser calculados (DR3 funciona apenas com a base CECAD).
4. **CH** — A identificação de situação de rua usa `marc_sit_rua` em vez do formulário suplementar 2. Técnicos devem verificar se a variável `marc_sit_rua` está disponível e preenchida na base CECAD do seu município.
5. **Todas as dimensões** — Usam nomes de colunas CECAD, não SAGICAD. O mapeamento completo está em `src/ivcad/mapeamento.py` e em `docs/mapeamento_campos.md`.
