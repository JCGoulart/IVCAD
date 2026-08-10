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
