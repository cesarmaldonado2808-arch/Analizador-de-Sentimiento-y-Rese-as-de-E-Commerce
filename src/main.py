import json
import os
from pathlib import Path
from dotenv import load_dotenv
from src.analyzer import BaseReviewAnalyzer, LLMReviewAnalyzer, RuleBasedReviewAnalyzer


def build_analyzer() -> BaseReviewAnalyzer:
    mode = os.getenv("ANALYZER_MODE", "llm").strip().lower()
    if mode == "rules":
        return RuleBasedReviewAnalyzer()

    try:
        return LLMReviewAnalyzer()
    except ValueError:
        print("Aviso: sin clave de API válida; usando RuleBasedReviewAnalyzer como respaldo.")
        return RuleBasedReviewAnalyzer()


def main() -> None:
    load_dotenv()

    input_path = Path("data/sample_reviews.json")
    output_dir = Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "report.json"

    with input_path.open("r", encoding="utf-8") as f:
        reviews = json.load(f)

    analyzer = build_analyzer()
    report = analyzer.analyze_batch(reviews)

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(report.model_dump(), f, ensure_ascii=False, indent=2)

    print(f"Análisis completado: {report.total_reviews} reseñas procesadas.")
    print(
        f"Positivas: {report.positive_count} | "
        f"Negativas: {report.negative_count} | "
        f"Neutras: {report.neutral_count}"
    )
    print(f"Reporte guardado en: {output_path}")


if __name__ == "__main__":
    main()