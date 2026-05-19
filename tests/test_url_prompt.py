from pathlib import Path

from prompt_harness.services.url_prompt_service import UrlPromptService
from prompt_harness.url_prompt.prompt_generator import UrlPromptGenerator
from prompt_harness.url_prompt.models import UrlPromptRequest


def test_url_prompt_generator_creates_model_specific_prompt():
    root = Path(__file__).resolve().parents[1]
    generator = UrlPromptGenerator(root)
    request = UrlPromptRequest(
        urls=["https://github.com/soxoj/maigret"],
        models=["claude", "qwen"],
        objective="URLを調査するためのプロンプトを作る",
    )
    prompts = generator.generate(request)
    assert len(prompts) == 2
    assert "<task>" in prompts[0].prompt
    assert "/think" in prompts[1].prompt
    assert "https://github.com/soxoj/maigret" in prompts[0].prompt


def test_url_prompt_package_builder_saves_files(tmp_path):
    root = Path(__file__).resolve().parents[1]
    service = UrlPromptService(root)
    package = service.build_package(
        urls=["https://github.com/tirth8205/code-review-graph"],
        models=["openai_gpt_5_5_thinking"],
        output_dir=tmp_path / "pkg",
        bundle_name="test_pkg",
        make_zip=True,
    )
    assert package.html_path and package.html_path.exists()
    assert package.json_path and package.json_path.exists()
    assert package.zip_path and package.zip_path.exists()
    assert package.prompts[0].output_path and package.prompts[0].output_path.exists()
    text = package.prompts[0].output_path.read_text(encoding="utf-8")
    assert "Final Answer Rule" in text
    assert "確認済み事実" in text
