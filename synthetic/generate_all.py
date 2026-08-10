"""Orquestrador da geração de dados sintéticos para o IVCAD.

Gera todos os arquivos necessários para testar o pipeline completo:
  1. Cadastro Único sintético (.parquet e .csv)
  2. Folha de pagamento PBF (.csv)
  3. Folha de pagamento BPC (.csv)

Uso:
    python -m synthetic.generate_all --output-dir synthetic_data --n-familias 1000 --seed 42
    python -m synthetic.generate_all --uf-profile corrected  # usa distribuição corrigida de UF
"""

from __future__ import annotations

import argparse
from pathlib import Path

import polars as pl

from synthetic.synthetic_cecad import gerar_cecad
from synthetic.synthetic_pbf import gerar_pbf
from synthetic.synthetic_bpc import gerar_bpc


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Gera dados sintéticos para o pipeline IVCAD.",
    )
    parser.add_argument(
        "--output-dir", "-o",
        default="synthetic_data",
        help="Diretório de saída para os arquivos gerados",
    )
    parser.add_argument(
        "--n-familias", "-n",
        type=int,
        default=1000,
        help="Número de famílias sintéticas (padrão: 1000)",
    )
    parser.add_argument(
        "--seed", "-s",
        type=int,
        default=42,
        help="Semente para reprodutibilidade (padrão: 42)",
    )
    parser.add_argument(
        "--uf-profile",
        choices=["legacy", "corrected"],
        default="legacy",
        help=(
            "Perfil de distribuição de UF para PBF e BPC: "
            "'legacy' (padrão) usa as tabelas históricas; "
            "'corrected' substitui RR duplicado por DF no PBF "
            "e adiciona DF ao BPC"
        ),
    )
    args = parser.parse_args(argv)

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # 1. Gerar Cadastro Único sintético
    # ------------------------------------------------------------------
    print(f"Gerando {args.n_familias} famílias sintéticas...")
    df_cecad = gerar_cecad(n_familias=args.n_familias, seed=args.seed)

    # Salvar como Parquet
    parquet_path = output / "cadunico" / "cadunico_sintetico.parquet"
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    df_cecad.write_parquet(str(parquet_path))
    print(f"  → Parquet: {parquet_path} ({df_cecad.height} pessoas)")

    # Salvar como CSV
    csv_path = output / "cadunico" / "cadunico_sintetico.csv"
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df_cecad.write_csv(str(csv_path))
    print(f"  → CSV: {csv_path}")

    # ------------------------------------------------------------------
    # 2. Extrair NIS para usar nas folhas de pagamento
    # ------------------------------------------------------------------
    nis_set = set(df_cecad.select("p.num_nis_pessoa_atual").to_series().to_list())
    nis_lista = list(nis_set)
    print(f"  → {len(nis_lista)} NIS únicos extraídos para PBF/BPC")

    # ------------------------------------------------------------------
    # 3. Gerar folha PBF
    # ------------------------------------------------------------------
    pbf_path = output / "pbf" / "pbf_sintetico_202606.csv"
    pbf_path.parent.mkdir(parents=True, exist_ok=True)
    gerar_pbf(nis_lista, str(pbf_path), seed=args.seed + 1, uf_profile=args.uf_profile)
    print(f"  → PBF: {pbf_path}")

    # ------------------------------------------------------------------
    # 4. Gerar folha BPC
    # ------------------------------------------------------------------
    bpc_path = output / "bpc" / "bpc_sintetico_202606.csv"
    bpc_path.parent.mkdir(parents=True, exist_ok=True)
    gerar_bpc(nis_lista, str(bpc_path), seed=args.seed + 2, uf_profile=args.uf_profile)
    print(f"  → BPC: {bpc_path}")

    # ------------------------------------------------------------------
    # 5. Resumo
    # ------------------------------------------------------------------
    print(f"\nConcluído! Arquivos gerados em: {output.resolve()}")
    print(f"  Famílias: {args.n_familias}")
    print(f"  Pessoas:  {df_cecad.height}")
    print(f"  Use: ivcad calcular {parquet_path} --pbf {pbf_path} --bpc {bpc_path}")


if __name__ == "__main__":
    main()
