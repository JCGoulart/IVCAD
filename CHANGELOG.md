# Changelog

## [0.1.1] — 2026-08-10

### Adicionado

- Nova API pública `calcular_arquivo(caminho, pbf=None, bpc=None)` para
  processar arquivos Parquet/CSV diretamente, em modo lazy (pouca memória).

### Corrigido

- Colunas de código passam a aceitar `String` ou inteiro (cast automático);
  `d.marc_sit_rua` é derivada de `p.marc_sit_rua` quando a coluna de família
  está ausente.
- NIS normalizado para string antes do join com as folhas PBF/BPC.
- CLI aceita extrações sem `d.marc_sit_rua` (nível família) quando
  `p.marc_sit_rua` (nível pessoa) está presente.

## [0.1.0] — 2026-08-10

Primeira versão pública da implementação do IVCAD para CECAD 2.0, incluindo:

- seis dimensões e 40 indicadores;
- processamento lazy/streaming com Polars;
- CLI para Parquet e CSV;
- integração opcional com folhas PBF e BPC;
- geradores e testes com dados sintéticos;
- documentação das adaptações em relação à metodologia original.

### Ajuste de conformidade metodológica — IVCAD v1.0.6

- `TQA5` deixou de considerar `9 = Empregador` como ocupação formal, em
  conformidade com a alteração registrada na ficha oficial do IN084.
- A ficha oficial registra a versão como `1.0.6 — XX/XX/2026`; a data
  publicada pela fonte oficial permanece incompleta e não é inferida aqui.
