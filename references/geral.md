## Visão Geral — IVCAD (IN084)

O **Índice de Vulnerabilidade das Famílias do Cadastro Único (IVCAD)** é um indicador sintético desenvolvido para mensurar e mapear o nível de vulnerabilidade social de cada família cadastrada no Cadastro Único.

### Ficha Técnica

| Parâmetro | Detalhe |
| --- | --- |
| **Identificador** | IN084 |
| **Unidade de Medida** | Família |
| **Domínio / Intervalo** | $[0, 1]$ (sendo $0 = \text{menor vulnerabilidade}$ e $1 = \text{maior vulnerabilidade}$) |
| **Fonte dos Dados** | Cadastro Único |
| **Periodicidade** | Mensal |
| **Desagregação** | Municipal |

---

## Metodologia e Cálculo

O cálculo do IVCAD opera em lógica binária agregada em dois níveis (indicadores $\rightarrow$ dimensões $\rightarrow$ índice final):

1. **Pontuação Binária de Indicadores:** Para cada um dos 40 indicadores, verifica-se a situação da família:
* **1:** Condição de vulnerabilidade presente.
* **0:** Condição de vulnerabilidade ausente.


2. **Índice por Dimensão:** Para cada uma das 6 dimensões, calcula-se a média aritmética simples (proporção de respostas $1$) dos seus respetivos indicadores.
3. **Índice Final (IVCAD):** O IVCAD é a média aritmética dos valores sintéticos obtidos nas 6 dimensões.

$$\text{IVCAD} = \frac{\text{NC} + \text{DPI} + \text{DCA} + \text{TQA} + \text{DR} + \text{CH}}{6}$$

---

## Estrutura das 6 Dimensões e 40 Indicadores

### 1. Necessidade de Cuidados (NC) — 7 Indicadores

Avalia a sobrecarga do arranjo familiar em relação à dependência de cuidados (crianças, idosos ou pessoas com deficiência).

* **NC1:** Presença de criança de 0 a 3 anos.
* **NC2:** Presença de criança de 0 a 6 anos.
* **NC3:** Presença de criança de 0 a 12 anos.
* **NC4:** Presença de pessoa com alguma deficiência.
* **NC5:** Presença de idoso de 60 anos ou mais.
* **NC6:** Metade ou menos dos membros está em idade adulta (18 a 59 anos).
* **NC7:** Metade ou menos dos membros é do sexo feminino e está em idade adulta (18 a 59 anos) e possuem membros com idade até 12 anos, com 60 anos ou mais, ou pessoa com deficiência.

---

### 2. Desenvolvimento na Primeira Infância (DPI) — 3 Indicadores

Foca no acesso à educação infantil e nos vínculos de responsabilidade familiar para crianças de 0 a 6 anos.

* **DPI1:** Possui criança de 4 a 6 anos que não frequenta ou nunca frequentou creche/pré-escola/escola.
* **DPI2:** Possui criança de 0 a 6 anos que não frequenta ou nunca frequentou creche/pré-escola/escola.
* **DPI3:** Possui criança de 0 a 6 anos que não seja filho ou enteado do responsável familiar.

---

### 3. Desenvolvimento de Crianças e Adolescentes (DCA) — 5 Indicadores

Mede violações de direitos, trabalho infantil, evasão escolar e distorção idade-série/analfabetismo na faixa de 7 a 17 anos.

* **DCA1:** Possui criança ou adolescente de 7 a 15 anos trabalhando.
* **DCA2:** Possui adolescente de 15 a 17 anos fora da escola.
* **DCA3:** Possui criança ou adolescente de 7 a 17 anos fora da escola.
* **DCA4:** Possui criança ou adolescente de 10 a 17 anos analfabeto.
* **DCA5:** Possui criança ou adolescente de 10 a 17 anos com mais de 2 anos de atraso escolar.

---

### 4. Trabalho e Qualificação de Adultos (TQA) — 7 Indicadores

Analisa a inserção no mercado de trabalho formal/informal e o nível de escolaridade dos adultos da residência.

* **TQA1:** Presença de adulto analfabeto ou analfabeto funcional.
* **TQA2:** Presença de adulto sem ensino fundamental completo.
* **TQA3:** Presença de adulto sem ensino médio completo.
* **TQA4:** Nenhum adulto ocupado.
* **TQA5:** Nenhum adulto ocupado no setor formal.
* **TQA6:** Nenhum adulto ocupado com rendimento do trabalho superior a 1 salário mínimo.
* **TQA7:** Nenhum adulto ocupado com rendimento do trabalho superior a 2 salários mínimos.

---

### 5. Disponibilidade de Recursos (DR) — 4 Indicadores

Mede o nível de fragilidade financeira e a dependência de programas de transferência de renda.

* **DR1:** Família sem renda ou benefícios socioassistenciais.
* **DR2:** Família em situação de pobreza mesmo considerando benefícios socioassistenciais.
* **DR3:** Família em situação de pobreza se não considerar benefício PBF (Programa Bolsa Família).
* **DR4:** Família em situação de pobreza se não considerar benefícios (PBF e BPC).

---

### 6. Condições Habitacionais (CH) — 14 Indicadores

Avalia a infraestrutura física do domicílio, adensamento excessivo, acesso a saneamento básico e custos com moradia.

* **CH1:** Domicílio particular improvisado ou situação de rua.
* **CH2:** Densidade de mais de 3 moradores por dormitório.
* **CH3:** Família despende mais de 30% de sua renda pré-PBF com aluguel.
* **CH4:** Família possui despesa com aluguel.
* **CH5:** Domicílio sem parede nem piso com material permanente.
* **CH6:** Domicílio sem parede ou piso com material permanente.
* **CH7:** Domicílio sem acesso adequado à água de rede geral de distribuição.
* **CH8:** Domicílio sem acesso adequado à água.
* **CH9:** Domicílio sem banheiro ou sanitário.
* **CH10:** Domicílio sem esgotamento sanitário adequado.
* **CH11:** Lixo não é coletado de forma direta.
* **CH12:** Lixo não é coletado de forma direta ou indireta.
* **CH13:** Domicílio sem acesso à eletricidade com medidor.
* **CH14:** Domicílio sem acesso à eletricidade.
