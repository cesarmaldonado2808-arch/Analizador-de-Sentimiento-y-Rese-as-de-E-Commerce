import os
from abc import ABC, abstractmethod
from collections import Counter
from google import genai
from google.genai import types # type: ignore
from src.schemas import BatchAnalysisReport, ReviewAnalysis


class BaseReviewAnalyzer(ABC):
    @abstractmethod
    def analyze_review(self, review_id: str, review_text: str) -> ReviewAnalysis:
        raise NotImplementedError

    def analyze_batch(self, reviews: list[dict[str, str]]) -> BatchAnalysisReport:
        results = [
            self.analyze_review(
                review_id=str(item.get("id", idx + 1)),
                review_text=item.get("text", ""),
            )
            for idx, item in enumerate(reviews)
        ]

        pos = sum(1 for r in results if r.sentiment == "positive")
        neg = sum(1 for r in results if r.sentiment == "negative")
        neu = sum(1 for r in results if r.sentiment == "neutral")

        strength_counts = Counter(s for r in results for s in r.strengths)
        flaw_counts = Counter(f for r in results for f in r.flaws)

        return BatchAnalysisReport(
            total_reviews=len(results),
            positive_count=pos,
            negative_count=neg,
            neutral_count=neu,
            top_strengths=[item for item, _ in strength_counts.most_common(5)],
            top_flaws=[item for item, _ in flaw_counts.most_common(5)],
            results=results,
        )


class RuleBasedReviewAnalyzer(BaseReviewAnalyzer):
    """Analizador base por reglas y palabras clave en español para pruebas rápidas."""

    POSITIVE_ASPECTS = {
        "batería": "Duración de batería",
        "rápid": "Envío rápido",
        "llegó rápido": "Envío rápido",
        "calidad": "Buena calidad general",
        "precio": "Buena relación calidad-precio",
        "cómod": "Buena comodidad",
        "recomiendo": "Alta recomendación",
        "excelente": "Valoración excelente",
    }

    NEGATIVE_ASPECTS = {
        "no funciona": "Producto no funciona",
        "defect": "Defecto de fábrica",
        "roto": "Llegó roto o dañado",
        "golpeada": "Daños en el empaque",
        "devolución": "Solicita devolución",
        "tarde": "Demora en la entrega",
        "aprieta": "Incomodidad en el uso",
        "malo": "Mala calidad percibida",
        "pesimo": "Experiencia pésima",
        "pésimo": "Experiencia pésima",
    }

    ACTION_KEYWORDS = (
        "no funciona",
        "defect",
        "roto",
        "golpeada",
        "devolución",
        "equivocado",
        "no llegó",
    )

    def analyze_review(self, review_id: str, review_text: str) -> ReviewAnalysis:
        text_lower = review_text.lower()

        strengths: list[str] = []
        for token, label in self.POSITIVE_ASPECTS.items():
            if token in text_lower and label not in strengths:
                strengths.append(label)

        flaws: list[str] = []
        for token, label in self.NEGATIVE_ASPECTS.items():
            if token in text_lower and label not in flaws:
                flaws.append(label)

        action_needed = any(kw in text_lower for kw in self.ACTION_KEYWORDS)

        if len(strengths) > len(flaws):
            sentiment = "positive"
        elif len(flaws) > len(strengths):
            sentiment = "negative"
        else:
            sentiment = "neutral"

        return ReviewAnalysis(
            review_id=review_id,
            review_text=review_text,
            sentiment=sentiment,
            strengths=strengths,
            flaws=flaws,
            action_needed=action_needed,
        )


class LLMReviewAnalyzer(BaseReviewAnalyzer):
    """Analizador basado en Gemini con salida estructurada validada por Pydantic."""

    SYSTEM_INSTRUCTION = (
        "Eres un analista de reseñas de e-commerce. "
        "Evalúa cada comentario y devuelve exclusivamente datos que cumplan el esquema solicitado. "
        "Clasifica 'sentiment' como 'positive', 'negative' o 'neutral'. "
        "Extrae 'strengths' (puntos fuertes concisos) y 'flaws' (fallos o fricciones concisos). "
        "Marca 'action_needed' en True solo si hay producto defectuoso, daño, error de envío, "
        "retraso grave o solicitud de devolución/reclamo."
    )

    def __init__(self, model: str = "gemini-3.5-flash-lite", api_key: str | None = None) -> None:
        resolved_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("LLM_API_KEY")
        if not resolved_key:
            raise ValueError(
                "Falta la clave de API. Configura GEMINI_API_KEY o LLM_API_KEY en el entorno o .env."
            )
        self.model = model
        self.client = genai.Client(api_key=resolved_key)

    def analyze_review(self, review_id: str, review_text: str) -> ReviewAnalysis:
        prompt = f"ID de reseña: {review_id}\nReseña:\n{review_text}"
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=self.SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=ReviewAnalysis,
                temperature=0.1,
            ),
        )

        if response.parsed is not None and isinstance(response.parsed, ReviewAnalysis):
            parsed = response.parsed
            return parsed.model_copy(
                update={"review_id": review_id, "review_text": review_text}
            )

        if not response.text:
            raise RuntimeError("El modelo no devolvió contenido estructurado.")

        validated = ReviewAnalysis.model_validate_json(response.text)
        return validated.model_copy(
            update={"review_id": review_id, "review_text": review_text}
        )