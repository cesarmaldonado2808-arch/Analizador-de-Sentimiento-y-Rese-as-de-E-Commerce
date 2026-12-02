import asyncio
from src.analyzer import LLMReviewAnalyzer, RuleBasedReviewAnalyzer

_SENTIMIENTO_MAP = {
    "positive": "positivo",
    "negative": "negativo",
    "neutral": "neutro",
}


async def analizar_resena_con_ia(
    texto: str,
    idioma: str = "es",
    use_rules: bool = False,
    review_id: str = "API-001",
    timeout_segundos: float = 20.0,
) -> dict:
    texto_limpio = texto.strip()
    if not texto_limpio:
        raise ValueError("El campo 'texto' no puede estar vacío.")

    contenido = f"Idioma: {idioma}\nReseña:\n{texto_limpio}"
    analyzer = RuleBasedReviewAnalyzer() if use_rules else LLMReviewAnalyzer()

    analisis = await asyncio.wait_for(
        asyncio.to_thread(
            analyzer.analyze_review,
            review_id=review_id,
            review_text=contenido,
        ),
        timeout=timeout_segundos,
    )

    return {
        "review_id": analisis.review_id,
        "sentimiento": _SENTIMIENTO_MAP.get(analisis.sentiment, "neutro"),
        "puntos_fuertes": analisis.strengths,
        "fallos": analisis.flaws,
        "requiere_accion": analisis.action_needed,
    }