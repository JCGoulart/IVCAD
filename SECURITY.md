# Segurança e dados

## Não envie dados pessoais

O repositório não deve conter dados reais do Cadastro Único, folhas de PBF ou
BPC, nem arquivos derivados que permitam identificar pessoas ou famílias.
Use exclusivamente os geradores em `synthetic/` para demonstrações e testes.

O diretório `raw/` é destinado a dados locais e está bloqueado pelo
`.gitignore`. Antes de publicar alterações, confira sempre o conteúdo de
`git status` e dos arquivos staged.

## Comunicação responsável

Para relatar uma possível vulnerabilidade no código ou uma exposição de dados,
abra uma issue sem anexar informações pessoais. Se o problema envolver dados
reais, descreva-o de forma mínima e solicite um canal privado ao mantenedor.
