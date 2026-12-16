"""Carga do modelo de machine learning e dos dados, com verificação de integridade."""
import hashlib
from pathlib import Path

import joblib
import pandas as pd

from model.modelo import Modelo


class ModeloAdulteradoError(RuntimeError):
    """O arquivo do modelo não corresponde ao hash registrado."""


class Carregador:
    """Responsável por carregar, a partir de uma pasta, o modelo exportado e os datasets."""

    def __init__(self, pasta: Path):
        self.pasta = Path(pasta)

    @staticmethod
    def calcular_hash(caminho: Path) -> str:
        """Retorna o SHA-256 de um arquivo."""
        sha256 = hashlib.sha256()
        with open(caminho, "rb") as arquivo:
            for bloco in iter(lambda: arquivo.read(65536), b""):
                sha256.update(bloco)
        return sha256.hexdigest()

    def carregar_modelo(self, arquivo_modelo: str, arquivo_hash: str) -> Modelo:
        """Carrega o pipeline (.pkl) somente se o SHA-256 bater com o valor registrado.

        Arquivos pickle podem executar código ao serem carregados, então a
        integridade é verificada ANTES do joblib.load.
        """
        caminho_modelo = self.pasta / arquivo_modelo
        hash_esperado = (self.pasta / arquivo_hash).read_text(encoding="utf-8").split()[0].strip()
        if self.calcular_hash(caminho_modelo) != hash_esperado:
            raise ModeloAdulteradoError(
                f"O hash de '{arquivo_modelo}' não confere com '{arquivo_hash}'. "
                "Se você substituiu o modelo de propósito, rode 'python gerar_hash.py'."
            )
        return Modelo(joblib.load(caminho_modelo))

    def carregar_dados(self, arquivo_csv: str, atributos: list[str], alvo: str):
        """Lê um CSV e o separa em atributos (X) e classe (y)."""
        dados = pd.read_csv(self.pasta / arquivo_csv)
        return dados[atributos], dados[alvo]
