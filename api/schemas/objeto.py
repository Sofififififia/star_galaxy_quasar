"""Esquemas de entrada e saída da API (validados pelo pydantic)."""
from pydantic import BaseModel, ConfigDict, Field

# Faixas físicas plausíveis, com uma pequena margem em torno do que o modelo viu no treino
# (magnitudes entre ~9,5 e ~32; redshift entre ~-0,01 e ~7). Valores como -9999 são rejeitados.
MAG_MIN, MAG_MAX = 5.0, 35.0
REDSHIFT_MIN, REDSHIFT_MAX = -0.02, 8.0


def _magnitude(filtro: str, exemplo: float):
    return Field(..., ge=MAG_MIN, le=MAG_MAX, description=f"Magnitude no filtro {filtro}", examples=[exemplo])


class ObjetoSchema(BaseModel):
    """Medidas de um objeto observado pelo telescópio."""

    model_config = ConfigDict(extra="forbid")

    u: float = _magnitude("u (ultravioleta)", 19.38)
    g: float = _magnitude("g (verde)", 19.40)
    r: float = _magnitude("r (vermelho)", 19.08)
    i: float = _magnitude("i (infravermelho próximo)", 19.16)
    z: float = _magnitude("z (infravermelho)", 19.34)
    redshift: float = Field(
        ..., ge=REDSHIFT_MIN, le=REDSHIFT_MAX, description="Deslocamento para o vermelho", examples=[1.3225]
    )


class PredicaoSchema(BaseModel):
    """Resultado da classificação."""

    classe: str = Field(..., examples=["QSO"])
    nome: str = Field(..., examples=["Quasar"])
    descricao: str
    probabilidades: dict[str, float] = Field(..., examples=[{"GALAXY": 0.02, "QSO": 0.98, "STAR": 0.0}])


class ErroSchema(BaseModel):
    mensagem: str
