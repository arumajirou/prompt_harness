from pathlib import Path

from prompt_harness.composer.prompt_builder import PromptBuilder
from prompt_harness.validators.prompt_validator import PromptValidator


def test_prompt_builder_contains_required_sections():
    root = Path(__file__).resolve().parents[1]
    prompt = PromptBuilder(root).build("テストテーマ", "beginner_short")
    errors = PromptValidator().validate(prompt)
    assert errors == []
    assert "テストテーマ" in prompt
