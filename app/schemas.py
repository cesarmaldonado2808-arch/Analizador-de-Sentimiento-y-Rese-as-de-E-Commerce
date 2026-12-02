from pydantic import BaseModel, Field


class SolicitudResena(BaseModel):
    texto: str = Field(..., min_length=1)
    idioma: str = Field(default="es")
    use_rules: bool = Field(default=False)
    review_id: str = Field(default="API-001")


class RespuestaResena(BaseModel):
    exito: bool
    review_id: str
    sentimiento: str
    puntos_fuertes: list[str]
    fallos: list[str]
    requiere_accion: bool