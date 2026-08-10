# Fontes, proveniência e versões

Este projeto é uma reimplementação independente da metodologia pública do
IN084. As fontes abaixo permitem reconstruir a lógica sem distribuir
microdados reais, mas não substituem a validação empírica nem a sintaxe interna
da SAGICAD, que não é pública.

## Metodologia oficial

- Ficha do indicador IN084: <https://wiki-sagi.mds.gov.br/home/DS/Cad/I/IN084>
- Página institucional do IVCAD:
  <https://www.gov.br/mds/pt-br/orgaos/SAGICAD/dados-e-ferramentas-informacionais/ivcad>
- Versão oficial visada: **1.0.6**. A ficha consultada registra a data como
  `XX/XX/2026`; a data incompleta é preservada como tal.
- A sintaxe oficial está disponível apenas para consulta interna ao Ministério.
  O código deste projeto é, portanto, uma reconstrução pública e auditável.

## Cadastro Único / CECAD 2.0

- Dicionário: <https://cecad.cidadania.gov.br/Dicionario_de_Variaveis_CECAD.pdf>
- Cópia utilizada no repositório: `references/dicionario_cadunico.csv`.
- A entrada esperada é uma linha por pessoa, com campos `d.*` de família
  repetidos para os membros e campos `p.*` de pessoa.
- O período de referência é uma propriedade da entrada (`d.ref_cad`), não uma
  constante universal do método. A CLI registra os valores encontrados nos
  metadados do Parquet de saída.

## PBF e BPC — Portal da Transparência

### Bolsa Família

- Download: <https://portaldatransparencia.gov.br/download-de-dados/novo-bolsa-familia>
- Dicionário: <https://portaldatransparencia.gov.br/dicionario-de-dados/bolsa-familia-pagamentos>
- Join: `NIS FAVORECIDO` → NIS do membro CECAD.

### BPC

- Download: <https://portaldatransparencia.gov.br/download-de-dados/bpc>
- Dicionário: <https://portaldatransparencia.gov.br/dicionario-de-dados/bpc>
- Join: `NIS BENEFICIÁRIO`; quando ausente, usa-se `NIS REPRESENTANTE LEGAL`.

Por padrão, as folhas são filtradas para a competência `202606`; a biblioteca
e a CLI permitem informar outra competência explicitamente. Os arquivos são
lidos com separador `;` e `utf8-lossy`, e têm `VALOR PARCELA` convertido do
formato brasileiro. Essa escolha de fonte pública pode divergir da folha ou da
fonte institucional usada no cálculo oficial. A competência efetivamente
utilizada é gravada nos metadados do resultado quando a folha é fornecida.

## Limitações de proveniência

- A implementação calcula todas as famílias da entrada; o universo oficial do
  IN084 não é filtrado automaticamente.
- CECAD substitui campos disponíveis apenas na base institucional, especialmente
  na identificação de situação de rua.
- PBF/BPC do Portal da Transparência substituem fontes institucionais e podem
  ter diferenças de cobertura, competência ou atualização.
- Dados sintéticos validam a lógica e o formato do pipeline, não a aderência
  estatística nem a equivalência de resultados em produção.
