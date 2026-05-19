from pathlib import Path

from prompt_harness.services.url_research_service import UrlResearchService
from prompt_harness.url_research.beginner_explainer import BeginnerExplainer
from prompt_harness.url_research.prompt_strategy import PromptStrategyGuide
from prompt_harness.url_research.url_classifier import UrlClassifier


def test_url_classifier_detects_github_repo():
    item = UrlClassifier().classify("https://github.com/soxoj/maigret")
    assert item.source_type == "github_repository"
    assert item.owner == "soxoj"
    assert item.repo == "maigret"


def test_beginner_explainer_rewrites_maigret_description():
    explainer = BeginnerExplainer()
    profile = explainer.infer_profile("soxoj/maigret", "Collect a dossier on a person by username from 3000+ sites")
    assert "公開プロフィール" in profile["essence"]
    assert "同意" in " ".join(profile["why_it_matters"])


def test_prompt_strategy_loads_model_notes():
    guide = PromptStrategyGuide(Path.cwd())
    notes = guide.notes_for("claude")
    assert notes
    assert any("確認済み事実" in note for note in notes)


def test_url_research_offline_report(tmp_path: Path):
    service = UrlResearchService(Path.cwd())
    result = service.build_report(
        urls=["https://github.com/soxoj/maigret"],
        output_html=tmp_path / "report.html",
        output_markdown=tmp_path / "report.md",
        output_json=tmp_path / "report.json",
        live_fetch=False,
    )
    assert result.html_path and result.html_path.exists()
    assert result.markdown_path and result.markdown_path.exists()
    assert result.json_path and result.json_path.exists()
    assert result.results[0].source_type == "github_repository"
    assert "soxoj/maigret" in result.html
    assert "検証チェックリスト" in result.html
