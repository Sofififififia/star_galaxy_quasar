"""Testes da rota de predição da API."""
import pytest

from app import app

QUASAR = {"u": 19.3769, "g": 19.40283, "r": 19.0815, "i": 19.16275, "z": 19.33864, "redshift": 1.322512}


@pytest.fixture
def cliente():
    app.config["TESTING"] = True
    return app.test_client()


def test_predicao_valida(cliente):
    resposta = cliente.post("/predicao", json=QUASAR)
    assert resposta.status_code == 200
    corpo = resposta.get_json()
    assert corpo["classe"] in {"STAR", "GALAXY", "QSO"}
    assert sum(corpo["probabilidades"].values()) == pytest.approx(1.0, abs=1e-3)


def test_rejeita_campo_ausente(cliente):
    incompleto = {k: v for k, v in QUASAR.items() if k != "redshift"}
    assert cliente.post("/predicao", json=incompleto).status_code == 422


@pytest.mark.parametrize("campo, valor", [
    ("u", -9999),       # valor sentinela do SDSS para "medida ausente"
    ("g", 99),          # magnitude fisicamente implausível
    ("redshift", -1),   # redshift negativo demais
    ("redshift", 50),   # redshift fora da faixa do treino
])
def test_rejeita_valor_fora_da_faixa(cliente, campo, valor):
    assert cliente.post("/predicao", json={**QUASAR, campo: valor}).status_code == 422


def test_rejeita_campo_extra(cliente):
    assert cliente.post("/predicao", json={**QUASAR, "plate": 1234}).status_code == 422
