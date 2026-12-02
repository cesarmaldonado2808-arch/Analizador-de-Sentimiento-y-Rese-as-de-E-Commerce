from types import SimpleNamespace
import pytest
from src.analyzer import LLMReviewAnalyzer, RuleBasedReviewAnalyzer
from src.schemas import ReviewAnalysis


def test_rule_based_positive_with_minor_flaw():
    analyzer = RuleBasedReviewAnalyzer()
    result = analyzer.analyze_review(
        "REV-1",
        "La batería dura muchísimo y llegó rápido, aunque la diadema aprieta.",
    )
    assert result.sentiment == "positive"
    assert "Duración de batería" in result.strengths
    assert "Envío rápido" in result.strengths
    assert "Incomodidad en el uso" in result.flaws
    assert result.action_needed is False


def test_rule_based_negative_triggers_action_needed():
    analyzer = RuleBasedReviewAnalyzer()
    result = analyzer.analyze_review(
        "REV-2",
        "Llegó roto y con la caja golpeada; pedí devolución.",
    )
    assert result.sentiment == "negative"
    assert result.action_needed is True
    assert "Llegó roto o dañado" in result.flaws


def test_batch_report_counts_and_top_aspects():
    analyzer = RuleBasedReviewAnalyzer()
    reviews = [
        {"id": "1", "text": "Excelente calidad y llegó rápido."},
        {"id": "2", "text": "No funciona y pedí devolución."},
        {"id": "3", "text": "Cumple para uso básico."},
    ]
    report = analyzer.analyze_batch(reviews)
    assert report.total_reviews == 3
    assert report.positive_count == 1
    assert report.negative_count == 1
    assert report.neutral_count == 1
    assert "Buena calidad general" in report.top_strengths
    assert "Producto no funciona" in report.top_flaws


def test_llm_analyzer_missing_api_key_raises(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    with pytest.raises(ValueError, match="Falta la clave de API"):
        LLMReviewAnalyzer()


def test_llm_analyzer_parses_structured_output(monkeypatch):
    fake_parsed = ReviewAnalysis(
        review_id="IGNORED",
        review_text="IGNORED",
        sentiment="negative",
        strengths=["Envío rápido"],
        flaws=["Batería se descarga rápido"],
        action_needed=False,
    )
    fake_response = SimpleNamespace(parsed=fake_parsed, text=None)

    class FakeModels:
        def generate_content(self, **kwargs):
            return fake_response

    class FakeClient:
        def __init__(self, api_key: str):
            self.api_key = api_key
            self.models = FakeModels()

    monkeypatch.setattr("src.analyzer.genai.Client", FakeClient)

    analyzer = LLMReviewAnalyzer(api_key="test-key")
    result = analyzer.analyze_review("REV-99", "Envío rápido, pero la batería dura poco.")

    assert result.review_id == "REV-99"
    assert result.review_text == "Envío rápido, pero la batería dura poco."
    assert result.sentiment == "negative"
    assert result.strengths == ["Envío rápido"]
    assert result.flaws == ["Batería se descarga rápido"]
    assert result.action_needed is False