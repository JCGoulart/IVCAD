"""Interface de linha de comando (CLI) do IVCAD.

Uso:
    ivcad calcular <cadunico.parquet|cadunico.csv> [--saida <output.parquet>]
        [--pbf <folha.csv>] [--bpc <folha.csv>] [--uf <UF>]
"""

import argparse
from pathlib import Path

import polars as pl

from . import ivcad
from .indicadores import dr
from .proveniencia import escrever_parquet_com_metadados, metadados_resultado

# Colunas mínimas necessárias para qualquer dimensão
_COLUNAS_COMUNS = {"d.cod_familiar_fam", "d.ref_cad", "p.dta_nasc_pessoa"}

# Colunas adicionais exigidas por cada dimensão
_COLUNAS_DIMENSOES = {
    "NC": {"p.cod_deficiencia_memb", "p.cod_sexo_pessoa"},
    "DPI": {"p.ind_frequenta_escola_memb", "p.cod_parentesco_rf_pessoa"},
    "DCA": {
        "p.ind_frequenta_escola_memb",
        "p.cod_sabe_ler_escrever_memb",
        "p.cod_curso_frequenta_memb",
        "p.cod_ano_serie_frequenta_memb",
        "p.cod_curso_frequentou_pessoa_memb",
        "p.cod_ano_serie_frequentou_memb",
        "p.ind_trabalho_infantil_pessoa",
        "p.cod_trabalhou_memb",
        "p.cod_afastado_trab_memb",
        "p.cod_principal_trab_memb",
    },
    "TQA": {
        "p.ind_frequenta_escola_memb",
        "p.cod_sabe_ler_escrever_memb",
        "p.cod_curso_frequenta_memb",
        "p.cod_ano_serie_frequenta_memb",
        "p.cod_curso_frequentou_pessoa_memb",
        "p.cod_ano_serie_frequentou_memb",
        "p.cod_trabalhou_memb",
        "p.cod_afastado_trab_memb",
        "p.cod_principal_trab_memb",
        "p.fx_renda_individual_808",
        "p.fx_renda_individual_805",
    },
    "DR": {"d.vlr_renda_media_fam", "d.vlr_renda_total_fam", "d.marc_pbf", "p.num_nis_pessoa_atual"},
    "CH": {
        "d.cod_especie_domic_fam",
        "d.marc_sit_rua",
        "p.marc_sit_rua",
        "d.qtd_pessoas_domic_fam",
        "d.qtd_comodos_dormitorio_fam",
        "d.val_desp_aluguel_fam",
        "d.vlr_renda_media_fam",
        "d.cod_material_piso_fam",
        "d.cod_material_domic_fam",
        "d.cod_abaste_agua_domic_fam",
        "d.cod_banheiro_domic_fam",
        "d.cod_escoa_sanitario_domic_fam",
        "d.cod_destino_lixo_domic_fam",
        "d.cod_iluminacao_domic_fam",
    },
}

_COLUNAS_TQA_RENDA = (
    ("p.fx_renda_individual_808", "fx_renda_individual_808"),
    ("p.fx_renda_individual_805", "fx_renda_individual_805"),
)


def _detectar_formato(caminho: Path) -> str:
    """Detecta o formato do arquivo de entrada pelo sufixo."""
    sufixo = caminho.suffix.lower()
    if sufixo == ".parquet":
        return "parquet"
    if sufixo == ".csv":
        return "csv"
    parser = argparse.ArgumentParser(prog="ivcad")
    parser.error(
        f"formato não suportado para '{caminho.name}'; "
        "use .parquet ou .csv"
    )
    return sufixo  # nunca alcançado, mas satisfaz o type checker


def _ler_entrada(caminho: Path, formato: str) -> pl.LazyFrame:
    """Lê o arquivo de entrada como LazyFrame."""
    if formato == "csv":
        return pl.scan_csv(caminho)
    return pl.scan_parquet(caminho)


def _validar_colunas(lf: pl.LazyFrame) -> None:
    """Verifica se as colunas necessárias para todas as dimensões estão presentes."""
    colunas_disponiveis = set(lf.collect_schema().names())
    faltantes_comuns = _COLUNAS_COMUNS - colunas_disponiveis
    if faltantes_comuns:
        raise SystemExit(
            f"Colunas comuns faltantes: {', '.join(sorted(faltantes_comuns))}"
        )

    # Verificar colunas de cada dimensão e reportar as que estão faltando
    for dim, cols in _COLUNAS_DIMENSOES.items():
        faltantes = cols - colunas_disponiveis
        if dim == "TQA":
            for coluna_prefixed, coluna_legada in _COLUNAS_TQA_RENDA:
                if coluna_prefixed in colunas_disponiveis:
                    faltantes.discard(coluna_prefixed)
                elif coluna_legada in colunas_disponiveis:
                    faltantes.discard(coluna_prefixed)
        # CH: d.marc_sit_rua (nível família) é opcional quando p.marc_sit_rua
        # existe — ch.calcular() a deriva por agregação dos membros da família.
        elif dim == "CH" and "d.marc_sit_rua" in faltantes and "p.marc_sit_rua" in colunas_disponiveis:
            faltantes.discard("d.marc_sit_rua")
        if faltantes:
            raise SystemExit(
                f"Colunas faltantes para a dimensão {dim}: "
                f"{', '.join(sorted(faltantes))}"
            )


def _referencias_cadunico(lf: pl.LazyFrame) -> list[str]:
    """Obtém as referências de cadastro presentes na entrada."""
    return (
        lf.select(pl.col("d.ref_cad").drop_nulls().unique().sort())
        .collect(engine="streaming")
        .get_column("d.ref_cad")
        .to_list()
    )


def main(argv: list[str] | None = None) -> None:
    """Calcula o IVCAD a partir de um arquivo Parquet ou CSV do Cadastro Único."""
    parser = argparse.ArgumentParser(
        prog="ivcad",
        description="Calcula o IVCAD (IN084) a partir dos dados do Cadastro Único.",
    )
    subparsers = parser.add_subparsers(dest="comando", required=True)

    calc = subparsers.add_parser("calcular", help="Calcula o IVCAD")
    calc.add_argument(
        "entrada",
        help="Arquivo .parquet ou .csv com os dados do Cadastro Único",
    )
    calc.add_argument(
        "--saida", "-o", default="ivcad_familias.parquet",
        help="Arquivo de saída Parquet (default: ivcad_familias.parquet)",
    )
    calc.add_argument("--pbf", help="Arquivo CSV da folha do PBF", default=None)
    calc.add_argument("--bpc", help="Arquivo CSV da folha do BPC", default=None)
    calc.add_argument("--uf", help="UF para filtrar as folhas de pagamento", default=None)
    calc.add_argument(
        "--competencia",
        default=dr.COMPETENCIA_PADRAO,
        help=(
            "Competência MÊS COMPETÊNCIA das folhas PBF/BPC "
            f"(default: {dr.COMPETENCIA_PADRAO})"
        ),
    )

    args = parser.parse_args(argv)
    if args.comando != "calcular":
        parser.error("comando desconhecido")

    entrada = Path(args.entrada)
    if not entrada.is_file():
        parser.error(f"arquivo de entrada não encontrado: {entrada}")
    if args.uf is not None and len(args.uf) != 2:
        parser.error("UF deve conter exatamente duas letras")

    formato = _detectar_formato(entrada)
    lf = _ler_entrada(entrada, formato)
    _validar_colunas(lf)
    referencias = _referencias_cadunico(lf)

    pbf_lf = (
        dr.carregar_pbf(args.pbf, args.uf, args.competencia)
        if args.pbf
        else None
    )
    bpc_lf = (
        dr.carregar_bpc(args.bpc, args.uf, args.competencia)
        if args.bpc
        else None
    )
    resultado = ivcad.calcular(lf, pbf_lf=pbf_lf, bpc_lf=bpc_lf)
    escrever_parquet_com_metadados(
        resultado,
        args.saida,
        metadados_resultado(
            referencias,
            args.competencia if args.pbf else None,
            args.competencia if args.bpc else None,
        ),
    )
    print(f"Resultado gravado em {args.saida} ({resultado.height} famílias).")


if __name__ == "__main__":
    main()
