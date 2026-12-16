"""Modelo de classificação de objetos astronômicos."""
import pandas as pd


class Modelo:
    """Encapsula o pipeline exportado pelo notebook (criação das cores + árvore de classificação)."""

    ATRIBUTOS = ["u", "g", "r", "i", "z", "redshift"]

    DESCRICOES = {
        "STAR": {
            "nome": "Estrela",
            "descricao": "Objeto da nossa própria galáxia, a Via Láctea. Por ser um objeto "
                         "próximo à Terra, tem redshift muito baixo.",
        },
        "GALAXY": {
            "nome": "Galáxia",
            "descricao": "Sistema com bilhões de estrelas fora da Via Láctea, que se afasta "
                         "de nós com a expansão do Universo.",
        },
        "QSO": {
            "nome": "Quasar",
            "descricao": "Núcleo extremamente luminoso de uma galáxia distante, alimentado "
                         "por um buraco negro supermassivo.",
        },
    }

    def __init__(self, pipeline):
        self.pipeline = pipeline

    def classificar_lote(self, X: pd.DataFrame):
        """Classifica vários objetos de uma vez (usado na avaliação do modelo)."""
        return self.pipeline.predict(X[self.ATRIBUTOS])

    def prever(self, medidas: dict[str, float]) -> dict:
        """Classifica um objeto a partir das 5 magnitudes e do redshift.

        O pipeline recebe os valores brutos: as cores são calculadas internamente.
        """
        entrada = pd.DataFrame([[medidas[a] for a in self.ATRIBUTOS]], columns=self.ATRIBUTOS)
        classe = str(self.pipeline.predict(entrada)[0])
        probabilidades = self.pipeline.predict_proba(entrada)[0]
        return {
            "classe": classe,
            **self.DESCRICOES[classe],
            "probabilidades": {
                str(c): round(float(p), 4) for c, p in zip(self.pipeline.classes_, probabilidades)
            },
        }
