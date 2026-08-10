# Changelog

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
