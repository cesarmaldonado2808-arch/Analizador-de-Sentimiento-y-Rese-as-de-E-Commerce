from typing import Literal
from pydantic import BaseModel, Field

Sentiment = Literal["positive", "negative", "neutral"]


class ReviewAnalysis(BaseModel):
    review_id: str = Field(..., description="Identificador único de la reseña")
    review_text: str = Field(..., description="Texto original de la reseña")
    sentiment: Sentiment = Field(..., description="Polaridad global: positive, negative o neutral")
    strengths: list[str] = Field(
        default_factory=list,
        description="Puntos fuertes o aspectos positivos mencionados",
    )
    flaws: list[str] = Field(
        default_factory=list,
        description="Fallos, defectos o puntos de fricción mencionados",
    )
    action_needed: bool = Field(
        default=False,
        description="True si reporta producto defectuoso, error de envío o devolución",
    )


class BatchAnalysisReport(BaseModel):
    total_reviews: int
    positive_count: int
    negative_count: int
    neutral_count: int
    top_strengths: list[str]
    top_flaws: list[str]
    results: list[ReviewAnalysis]