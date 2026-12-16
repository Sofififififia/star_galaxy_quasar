"""API que classifica objetos astronômicos (estrela, galáxia ou quasar)."""
from pathlib import Path

from flask import redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag

from model import Carregador
from schemas import ErroSchema, ObjetoSchema, PredicaoSchema

PASTA_MODELO = Path(__file__).parent / "ml_model"

info = Info(
    title="API de Classificação SDSS",
    version="1.0.0",
    description="Classifica um objeto do céu como estrela, galáxia ou quasar a partir "
                "das magnitudes nos filtros u, g, r, i, z e do redshift.",
)
app = OpenAPI(__name__, info=info)
CORS(app)

# O modelo é carregado uma única vez, na inicialização (modelo embarcado no back-end)
modelo = Carregador(PASTA_MODELO).carregar_modelo("modelo_sdss.pkl", "modelo_sdss.sha256")

tag_doc = Tag(name="Documentação", description="Documentação da API (Swagger)")
tag_predicao = Tag(name="Predição", description="Classificação de objetos astronômicos")


@app.get("/", tags=[tag_doc])
def home():
    """Redireciona para a documentação Swagger."""
    return redirect("/openapi/swagger")


@app.post(
    "/predicao",
    tags=[tag_predicao],
    responses={200: PredicaoSchema, 400: ErroSchema},
)
def predizer(body: ObjetoSchema):
    """Classifica um objeto como estrela, galáxia ou quasar.

    Recebe as cinco magnitudes e o redshift. Valores fora das faixas físicas
    plausíveis são rejeitados com o código 422.
    """
    try:
        return modelo.prever(body.model_dump()), 200
    except Exception:  # não expõe detalhes internos ao cliente
        app.logger.exception("Erro ao realizar a predição")
        return {"mensagem": "Não foi possível realizar a predição."}, 400


if __name__ == "__main__":
    app.run(debug=False)
