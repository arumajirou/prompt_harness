from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from prompt_harness.composer.config_loader import ConfigLoader
from prompt_harness.composer.prompt_builder import PromptBuilder
from prompt_harness.project import find_project_root
from prompt_harness.validators.prompt_validator import PromptValidator


@dataclass(slots=True)
class PromptGenerationResult:
    prompt: str
    output_path: Path | None
    warnings: list[str]


class PromptGenerationService:
    """CLIとGUIから共通利用するプロンプト生成サービス。"""

    def __init__(self, project_root: Path | None = None):
        self.project_root = find_project_root(project_root)
        self.builder = PromptBuilder(self.project_root)
        self.loader = ConfigLoader(self.project_root)
        self.validator = PromptValidator()

    def list_profiles(self) -> dict:
        return self.loader.load_yaml("configs/prompt_profiles.yaml").get("profiles", {})

    def build(
        self,
        topic: str,
        profile_name: str,
        output: Path | None = None,
    ) -> PromptGenerationResult:
        prompt = self.builder.build(topic=topic, profile_name=profile_name)
        warnings = self.validator.validate(prompt)
        output_path: Path | None = None
        if output is not None:
            output_path = output if output.is_absolute() else self.project_root / output
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(prompt, encoding="utf-8")
        return PromptGenerationResult(prompt=prompt, output_path=output_path, warnings=warnings)
