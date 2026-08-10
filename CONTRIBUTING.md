# Contribuindo

Obrigado por contribuir com o IVCAD. O projeto busca manter uma implementação
reprodutível e auditável para bases CECAD 2.0.

## Desenvolvimento local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Os testes usam exclusivamente dados sintéticos gerados em memória ou pelos
geradores em `synthetic/`. Não envie bases reais, identificadores pessoais,
folhas de pagamento ou resultados derivados de dados pessoais.

## Pull requests

- Explique a motivação e o impacto metodológico da mudança.
- Adicione ou atualize testes para alterações de cálculo.
- Documente qualquer divergência em relação à metodologia original.
- Execute `pytest` antes de abrir o pull request.
- Mantenha o escopo de cada pull request pequeno e revisável.
