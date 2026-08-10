"""Integration tests for final IVCAD aggregation and CLI."""

import polars as pl
import pytest

from ivcad import ivcad
from ivcad import cli

COD = "d.cod_familiar_fam"


def _dim(nome: str, valor: float) -> pl.DataFrame:
    return pl.DataFrame({COD: ["F000001"], nome: [valor]})


def test_calcular_agrega_seis_dimensoes_e_calcula_media(monkeypatch):
    valores = {"NC": 1.0, "DPI": 0.0, "DCA": 0.25, "TQA": 0.5, "DR": 0.75, "CH": 1.0}
    for nome, valor in valores.items():
        monkeypatch.setattr(ivcad.DIMENSOES[nome], "calcular", lambda *args, _n=nome, **kwargs: _dim(_n, valores[_n]))

    resultado = ivcad.calcular(pl.DataFrame({COD: ["F000001"]}))

    assert resultado[COD].to_list() == ["F000001"]
    assert all(resultado[nome][0] == pytest.approx(valor) for nome, valor in valores.items())
    assert resultado["IVCAD"][0] == pytest.approx(sum(valores.values()) / 6)


def test_calcular_preserva_uma_linha_por_familia(monkeypatch):
    familias = ["F000002", "F000001"]
    for nome in ivcad.DIMENSOES:
        monkeypatch.setattr(
            ivcad.DIMENSOES[nome],
            "calcular",
            lambda *args, _n=nome, **kwargs: pl.DataFrame({COD: familias, _n: [0.0, 1.0]}),
        )

    resultado = ivcad.calcular(pl.DataFrame({COD: familias}))
    assert resultado[COD].to_list() == ["F000001", "F000002"]
    assert resultado.height == 2
    assert resultado["IVCAD"].to_list() == [pytest.approx(1.0), pytest.approx(0.0)]


def test_cli_help(capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["--help"])
    assert exc.value.code == 0
    assert "calcular" in capsys.readouterr().out


def test_cli_help_documents_competencia_das_folhas(capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["calcular", "--help"])
    assert exc.value.code == 0
    assert "competencia" in capsys.readouterr().out.lower()


def test_cli_rejeita_entrada_inexistente():
    with pytest.raises(SystemExit) as exc:
        cli.main(["calcular", "/tmp/arquivo-que-nao-existe.parquet"])
    assert exc.value.code == 2


def _schema_sem_coluna(coluna: str) -> pl.LazyFrame:
    """LazyFrame com todas as colunas exigidas pelas dimensões, exceto `coluna`."""
    cols = set(cli._COLUNAS_COMUNS)
    for dim_cols in cli._COLUNAS_DIMENSOES.values():
        cols |= set(dim_cols)
    cols.discard(coluna)
    return pl.DataFrame({c: [None] for c in sorted(cols)}).lazy()


def test_cli_aceita_ch_sem_d_marc_sit_rua_quando_p_existe():
    # Extrações do CECAD podem ter apenas p.marc_sit_rua (nível pessoa);
    # ch.calcular() deriva d.marc_sit_rua por agregação da família.
    cli._validar_colunas(_schema_sem_coluna("d.marc_sit_rua"))


def test_cli_rejeita_ch_sem_marc_sit_rua():
    with pytest.raises(SystemExit) as exc:
        cli._validar_colunas(_schema_sem_coluna("p.marc_sit_rua"))
    assert "CH" in str(exc.value)
