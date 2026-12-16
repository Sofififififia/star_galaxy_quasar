"""Testes do modelo de machine learning.

Garantem que o modelo embarcado no back-end atende aos requisitos definidos no
notebook. Se o arquivo do modelo for substituído por um modelo que não atenda a
algum requisito, os testes falham e a nova versão não deve ser implantada.

As predições são avaliadas no Golden dataset: os ~20 mil objetos do conjunto de
teste (holdout), que o modelo nunca viu no treino e cujas classes foram
confirmadas pela análise espectroscópica do SDSS.
"""
import time
from pathlib import Path

import pytest

from model import Avaliador, Carregador, Modelo

PASTA_MODELO = Path(__file__).resolve().parent.parent / "ml_model"
ARQUIVO_MODELO = "modelo_sdss.pkl"

# Requisitos de desempenho (definidos na seção 13 do notebook)
ACURACIA_MINIMA = 0.96
F1_MACRO_MINIMO = 0.95
RECALL_QSO_MINIMO = 0.90

# Requisitos operacionais (o modelo roda embarcado no back-end)
TEMPO_MAXIMO_INFERENCIA_MS = 100   # tempo para classificar um objeto pela aplicação
TAMANHO_MAXIMO_MODELO_MB = 5       # tamanho do arquivo .pkl


@pytest.fixture(scope="module")
def carregador():
    return Carregador(PASTA_MODELO)


@pytest.fixture(scope="module")
def modelo(carregador):
    return carregador.carregar_modelo(ARQUIVO_MODELO, "modelo_sdss.sha256")


@pytest.fixture(scope="module")
def metricas(carregador, modelo):
    X, y = carregador.carregar_dados("golden_dataset_sdss.csv", Modelo.ATRIBUTOS, "class")
    return Avaliador().avaliar(modelo, X, y)


# ---------------------------------------------------------------- Desempenho

def test_acuracia_minima(metricas):
    assert metricas["acuracia"] >= ACURACIA_MINIMA, (
        f"Acurácia {metricas['acuracia']:.4f} abaixo do mínimo de {ACURACIA_MINIMA}"
    )


def test_f1_macro_minimo(metricas):
    assert metricas["f1_macro"] >= F1_MACRO_MINIMO, (
        f"F1 macro {metricas['f1_macro']:.4f} abaixo do mínimo de {F1_MACRO_MINIMO}"
    )


def test_recall_quasar_minimo(metricas):
    assert metricas["recall_qso"] >= RECALL_QSO_MINIMO, (
        f"Recall de QSO {metricas['recall_qso']:.4f} abaixo do mínimo de {RECALL_QSO_MINIMO}"
    )


# ---------------------------------------------------------------- Características operacionais

def test_tempo_de_inferencia(modelo):
    """Mede o tempo de uma predição individual, como acontece em cada requisição da API."""
    objeto = {"u": 21.29851, "g": 21.04818, "r": 20.68341, "i": 20.54244, "z": 20.42633, "redshift": 1.91942}
    modelo.prever(objeto)  # aquecimento: a primeira chamada inclui custos de inicialização

    repeticoes = 50
    inicio = time.perf_counter()
    for _ in range(repeticoes):
        modelo.prever(objeto)
    tempo_medio_ms = (time.perf_counter() - inicio) / repeticoes * 1000

    assert tempo_medio_ms <= TEMPO_MAXIMO_INFERENCIA_MS, (
        f"Tempo médio de inferência de {tempo_medio_ms:.1f} ms acima do máximo de {TEMPO_MAXIMO_INFERENCIA_MS} ms"
    )


def test_tamanho_do_modelo():
    tamanho_mb = (PASTA_MODELO / ARQUIVO_MODELO).stat().st_size / 1024 ** 2
    assert tamanho_mb <= TAMANHO_MAXIMO_MODELO_MB, (
        f"Modelo com {tamanho_mb:.2f} MB, acima do máximo de {TAMANHO_MAXIMO_MODELO_MB} MB"
    )
