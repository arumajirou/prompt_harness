from __future__ import annotations

from pathlib import Path

from prompt_harness.validators.mermaid_validator import MermaidValidator
from prompt_harness.validators.prompt_validator import PromptValidator


class ValidationService:
    """GUI表示用の軽量バリデーションサービス。"""

    def validate_topic(self, topic: str) -> list[str]:
        errors: list[str] = []
        if not topic.strip():
            errors.append("テーマが空です。")
        if len(topic.strip()) < 8:
            errors.append("テーマが短すぎる可能性があります。")
        return errors

    def validate_prompt(self, prompt: str) -> list[str]:
        return PromptValidator().validate(prompt)

    def validate_mermaid(self, code: str) -> list[str]:
        return MermaidValidator().validate(code)

    def validate_output_path(self, path: Path) -> list[str]:
        if not path.name:
            return ["出力ファイル名が空です。"]
        return []
