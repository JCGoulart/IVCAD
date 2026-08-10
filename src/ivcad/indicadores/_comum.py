"""Utilitários compartilhados entre as dimensões do IVCAD.

Concentra o que é comum a todas as dimensões:

* Nome da coluna-chave de família (``d.cod_familiar_fam``) e das colunas de
  data (``d.ref_cad`` e ``p.dta_nasc_pessoa``).
* Cálculo da variável ``IDADE`` (anos completos) a partir de ``d.ref_cad`` e
  ``p.dta_nasc_pessoa`` — a mesma lógica validada na dimensão NC.

O pipeline segue o mesmo padrão memory efficient de ``nc.py``: operações
lazy com ``collect(engine="streaming")`` e projection pushdown para o leitor
de parquet (apenas as colunas necessárias são decodificadas).
"""

import polars as pl

# Colunas-chave comuns a todas as dimensões
COD_FAMILIAR = "d.cod_familiar_fam"
REF_CAD = "d.ref_cad"
DTA_NASC = "p.dta_nasc_pessoa"

# Colunas do CadÚnico usadas por todas as dimensões
COLUNAS_COMUNS = [COD_FAMILIAR, REF_CAD, DTA_NASC]

# Frequência escolar (usada por DPI e DCA):
# '1' = Sim, rede pública; '2' = Sim, rede particular; '3' = Não, já
# frequentou; '4' = Nunca frequentou
IND_FREQUENTA_ESCOLA = "p.ind_frequenta_escola_memb"
# Valores que indicam pessoa fora da escola (não frequenta ou nunca frequentou)
FORA_ESCOLA = ("3", "4")

# Colunas do CadÚnico para o cálculo de ANOS_ESTUDO (DCA5)
COD_CURSO_FREQUENTA = "p.cod_curso_frequenta_memb"
COD_ANO_SERIE_FREQUENTA = "p.cod_ano_serie_frequenta_memb"
COD_CURSO_FREQUENTOU = "p.cod_curso_frequentou_pessoa_memb"
COD_ANO_SERIE_FREQUENTOU = "p.cod_ano_serie_frequentou_memb"
COD_SABE_LER_ESCREVER = "p.cod_sabe_ler_escrever_memb"

COLUNAS_ANOS_ESTUDO = [
    IND_FREQUENTA_ESCOLA,
    COD_CURSO_FREQUENTA,
    COD_ANO_SERIE_FREQUENTA,
    COD_CURSO_FREQUENTOU,
    COD_ANO_SERIE_FREQUENTOU,
    COD_SABE_LER_ESCREVER,
]

# Nomes das colunas auxiliares criadas internamente
REF_CAD_DATE = "_ref_cad_date"
DTA_NASC_DATE = "_dta_nasc_date"
IDADE = "_idade"
ANOS_ESTUDO = "_anos_estudo"


def calcular_idade(ref_cad: pl.Expr, dta_nasc: pl.Expr) -> pl.Expr:
    """Idade em anos completos: piso da diferença em anos entre ref_cad e nascimento.

    Ex.: nascido em 2020-05-10 com referência em 2023-05-09 → 2 anos;
         com referência em 2023-05-10 → 3 anos.
    """
    anos = ref_cad.dt.year() - dta_nasc.dt.year()
    ainda_nao_fez_aniversario = (ref_cad.dt.month() < dta_nasc.dt.month()) | (
        (ref_cad.dt.month() == dta_nasc.dt.month())
        & (ref_cad.dt.day() < dta_nasc.dt.day())
    )
    return (anos - ainda_nao_fez_aniversario.cast(pl.Int64)).cast(pl.Int64)


def preparar_datas_idade(lf: pl.LazyFrame) -> pl.LazyFrame:
    """Converte as datas e adiciona a coluna ``IDADE`` (anos completos).

    Espera um LazyFrame contendo ao menos ``d.ref_cad`` e
    ``p.dta_nasc_pessoa`` (string no formato ``YYYY-MM-DD``). Adiciona as
    colunas auxiliares ``_ref_cad_date``, ``_dta_nasc_date`` e ``_idade``.
    """
    return (
        lf.with_columns(
            pl.col(REF_CAD).str.to_date("%Y-%m-%d").alias(REF_CAD_DATE),
            pl.col(DTA_NASC).str.to_date("%Y-%m-%d").alias(DTA_NASC_DATE),
        )
        .with_columns(
            calcular_idade(pl.col(REF_CAD_DATE), pl.col(DTA_NASC_DATE)).alias(IDADE)
        )
    )


# ---------------------------------------------------------------------------
# ANOS_ESTUDO — anos completos de estudo da pessoa
# ---------------------------------------------------------------------------
#
# Algoritmo em 3 passos (ordem de prioridade):
#   Passo 1 — zero-out: IDADE ≤ 4 OU não sabe ler/escrever → 0 anos.
#   Passo 2 — frequenta escola atualmente (ind_frequenta ∈ {'1','2'}):
#             curso + série atual → anos de estudo (série atual **não** conta).
#   Passo 3 — não frequenta (ind_frequenta ∈ {'3','4'}):
#             curso mais elevado frequentado + última série → anos de estudo.
#   Catch-all → 0.
#
# As tabelas de mapeamento curso/série → anos seguem a metodologia IVCAD,
# documentada em docs/metodologia.md (dimensão DCA, indicador DCA5).


def _construir_cadeia_when(regras: list[tuple[pl.Expr, int]]) -> pl.Expr:
    """Constrói ``pl.when(c0).then(v0).when(c1).then(v1)...otherwise(0)``."""
    if not regras:
        return pl.lit(0)
    cadeia = pl.when(regras[0][0]).then(pl.lit(regras[0][1]))
    for cond, val in regras[1:]:
        cadeia = cadeia.when(cond).then(pl.lit(val))
    return cadeia.otherwise(pl.lit(0))


def _mapear_ano_serie(
    base: pl.Expr,
    col_ano: str,
    tabela: dict[int, int],
) -> list[tuple[pl.Expr, int]]:
    """Gera regras (cond, anos) para cada entrada da tabela ano→anos."""
    return [
        (base & (pl.col(col_ano).cast(pl.Utf8) == str(ano)), val) for ano, val in tabela.items()
    ]


def _expr_anos_estudo() -> pl.Expr:
    """Expressão polars que calcula ANOS_ESTUDO por pessoa."""
    regras: list[tuple[pl.Expr, int]] = []

    idade = pl.col(IDADE)
    frequenta = pl.col(IND_FREQUENTA_ESCOLA).cast(pl.Utf8).is_in(("1", "2"))
    nao_frequenta = pl.col(IND_FREQUENTA_ESCOLA).cast(pl.Utf8).is_in(("3", "4"))

    # ==================================================================
    # Passo 1 — zero-out (sempre vence)
    # ==================================================================
    regras.append(((idade <= 4) | (pl.col(COD_SABE_LER_ESCREVER).cast(pl.Utf8) == "2"), 0))

    # ==================================================================
    # Passo 2 — frequenta escola atualmente
    # ==================================================================

    # Educação infantil / alfabetização → 0
    regras.append(
        (frequenta & pl.col(COD_CURSO_FREQUENTA).cast(pl.Utf8).is_in(("1", "2", "3", "9", "12")), 0)
    )
    # EF 9 anos, 1º e 2º ano → 0
    regras.append(
        (
            frequenta
            & (pl.col(COD_CURSO_FREQUENTA).cast(pl.Utf8) == "5")
            & pl.col(COD_ANO_SERIE_FREQUENTA).cast(pl.Utf8).is_in(("1", "2")),
            0,
        )
    )

    # EF 8 anos (curso='4')
    regras.extend(
        _mapear_ano_serie(
            frequenta & (pl.col(COD_CURSO_FREQUENTA).cast(pl.Utf8) == "4"),
            COD_ANO_SERIE_FREQUENTA,
            {2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 7},
        )
    )

    # EF Especial (curso='6') — mesma tabela do EF 8 anos
    regras.extend(
        _mapear_ano_serie(
            frequenta & (pl.col(COD_CURSO_FREQUENTA).cast(pl.Utf8) == "6"),
            COD_ANO_SERIE_FREQUENTA,
            {2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 7},
        )
    )

    # EF 9 anos (curso='5'), anos 3 a 9
    regras.extend(
        _mapear_ano_serie(
            frequenta & (pl.col(COD_CURSO_FREQUENTA).cast(pl.Utf8) == "5"),
            COD_ANO_SERIE_FREQUENTA,
            {3: 1, 4: 2, 5: 3, 6: 4, 7: 5, 8: 6, 9: 7},
        )
    )

    # Ensino Médio regular (curso='7')
    regras.extend(
        _mapear_ano_serie(
            frequenta & (pl.col(COD_CURSO_FREQUENTA).cast(pl.Utf8) == "7"),
            COD_ANO_SERIE_FREQUENTA,
            {1: 8, 2: 9, 3: 10, 4: 10},
        )
    )

    # Ensino Médio especial (curso='8')
    regras.extend(
        _mapear_ano_serie(
            frequenta & (pl.col(COD_CURSO_FREQUENTA).cast(pl.Utf8) == "8"),
            COD_ANO_SERIE_FREQUENTA,
            {1: 8, 2: 9, 3: 10, 4: 10},
        )
    )

    # EM EJA (curso='11') → 8
    regras.append((frequenta & (pl.col(COD_CURSO_FREQUENTA).cast(pl.Utf8) == "11"), 8))

    # Pré-vestibular (curso='14') → 11
    regras.append((frequenta & (pl.col(COD_CURSO_FREQUENTA).cast(pl.Utf8) == "14"), 11))

    # Superior (curso='13') → 13
    regras.append((frequenta & (pl.col(COD_CURSO_FREQUENTA).cast(pl.Utf8) == "13"), 13))

    # ==================================================================
    # Passo 3 — NÃO frequenta escola
    # ==================================================================

    # Educação infantil / alfabetização / nenhum → 0
    regras.append(
        (
            nao_frequenta
            & pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8).is_in(("1", "2", "3", "14", "15")),
            0,
        )
    )
    # EF 9 anos, 1º ano → 0
    regras.append(
        (
            nao_frequenta
            & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "6")
            & (pl.col(COD_ANO_SERIE_FREQUENTOU).cast(pl.Utf8) == "1"),
            0,
        )
    )

    # EF 8 anos 1ª-4ª (curso_frequentou='4')
    base_ef8_1a4 = nao_frequenta & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "4")
    regras.extend(
        _mapear_ano_serie(base_ef8_1a4, COD_ANO_SERIE_FREQUENTOU, {1: 1, 2: 2, 3: 3, 4: 4})
    )
    regras.append((base_ef8_1a4 & (pl.col(COD_ANO_SERIE_FREQUENTOU).cast(pl.Utf8) == "10"), 1))

    # EF 8 anos 5ª-8ª (curso_frequentou='5')
    base_ef8_5a8 = nao_frequenta & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "5")
    regras.extend(
        _mapear_ano_serie(base_ef8_5a8, COD_ANO_SERIE_FREQUENTOU, {1: 5, 2: 6, 3: 7, 4: 8})
    )
    regras.append((base_ef8_5a8 & (pl.col(COD_ANO_SERIE_FREQUENTOU).cast(pl.Utf8) == "10"), 8))

    # EF Especial (curso_frequentou='7')
    base_efesp = nao_frequenta & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "7")
    regras.extend(
        _mapear_ano_serie(
            base_efesp,
            COD_ANO_SERIE_FREQUENTOU,
            {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7, 8: 8},
        )
    )
    regras.append((base_efesp & (pl.col(COD_ANO_SERIE_FREQUENTOU).cast(pl.Utf8) == "10"), 1))

    # EF 9 anos (curso_frequentou='6')
    base_ef9 = nao_frequenta & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "6")
    regras.extend(
        _mapear_ano_serie(
            base_ef9, COD_ANO_SERIE_FREQUENTOU, {2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 7, 9: 8}
        )
    )
    regras.append((base_ef9 & (pl.col(COD_ANO_SERIE_FREQUENTOU).cast(pl.Utf8) == "10"), 8))

    # EJA EF séries iniciais (curso_frequentou='10') → 0
    regras.append(
        (nao_frequenta & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "10"), 0)
    )

    # EJA EF séries finais (curso_frequentou='11') → 8
    regras.append(
        (nao_frequenta & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "11"), 8)
    )

    # Ensino Médio regular (curso_frequentou='8')
    base_em = nao_frequenta & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "8")
    regras.extend(
        _mapear_ano_serie(base_em, COD_ANO_SERIE_FREQUENTOU, {1: 9, 2: 10, 3: 11, 4: 11})
    )
    regras.append((base_em & (pl.col(COD_ANO_SERIE_FREQUENTOU).cast(pl.Utf8) == "10"), 11))

    # Ensino Médio especial (curso_frequentou='9')
    base_em_esp = nao_frequenta & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "9")
    regras.extend(
        _mapear_ano_serie(base_em_esp, COD_ANO_SERIE_FREQUENTOU, {1: 9, 2: 10, 3: 11, 4: 11})
    )
    regras.append((base_em_esp & (pl.col(COD_ANO_SERIE_FREQUENTOU).cast(pl.Utf8) == "10"), 11))

    # EM EJA (curso_frequentou='12') → 8
    regras.append(
        (nao_frequenta & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "12"), 8)
    )

    # Superior (curso_frequentou='13') → 14
    regras.append(
        (nao_frequenta & (pl.col(COD_CURSO_FREQUENTOU).cast(pl.Utf8) == "13"), 14)
    )

    return _construir_cadeia_when(regras)


def calcular_anos_estudo(lf: pl.LazyFrame) -> pl.LazyFrame:
    """Adiciona a coluna ``_anos_estudo`` (Int64) ao LazyFrame.

    **Pré-requisito:** ``preparar_datas_idade(lf)`` deve ter sido chamada
    antes, de modo que as colunas ``_idade`` e ``_ref_cad_date`` /
    ``_dta_nasc_date`` já existam.

    O LazyFrame deve conter também as colunas listadas em
    ``COLUNAS_ANOS_ESTUDO``.
    """
    return lf.with_columns(_expr_anos_estudo().alias(ANOS_ESTUDO))
