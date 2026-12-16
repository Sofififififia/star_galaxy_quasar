"""Registra o SHA-256 do modelo. Rode este script sempre que substituir o arquivo .pkl.

Uso (dentro da pasta api):  python gerar_hash.py
"""
from pathlib import Path

from model import Carregador

PASTA_MODELO = Path(__file__).parent / "ml_model"

if __name__ == "__main__":
    caminho_modelo = PASTA_MODELO / "modelo_sdss.pkl"
    valor = Carregador.calcular_hash(caminho_modelo)
    (PASTA_MODELO / "modelo_sdss.sha256").write_text(f"{valor}  {caminho_modelo.name}\n", encoding="utf-8")
    print(f"Hash registrado: {valor}")
