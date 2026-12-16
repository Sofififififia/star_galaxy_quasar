"""Avaliação do desempenho do modelo."""
from sklearn.metrics import accuracy_score, f1_score, recall_score

from model.modelo import Modelo


class Avaliador:
    """Calcula as métricas usadas nos requisitos de desempenho do modelo."""

    def avaliar(self, modelo: Modelo, X, y) -> dict[str, float]:
        """Retorna acurácia, F1 macro e recall da classe QSO (quasar)."""
        predicoes = modelo.classificar_lote(X)
        return {
            "acuracia": accuracy_score(y, predicoes),
            "f1_macro": f1_score(y, predicoes, average="macro"),
            "recall_qso": recall_score(y, predicoes, labels=["QSO"], average="macro"),
        }
