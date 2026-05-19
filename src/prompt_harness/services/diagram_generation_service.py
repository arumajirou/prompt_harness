from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from prompt_harness.project import find_project_root
from prompt_harness.renderers.mermaid_renderer import MermaidRenderer
from prompt_harness.validators.mermaid_validator import MermaidValidator


@dataclass(slots=True)
class DiagramGenerationResult:
    code: str
    output_path: Path | None
    warnings: list[str]


class DiagramGenerationService:
    """Mermaid図を生成するサービス。"""

    def __init__(self, project_root: Path | None = None):
        self.project_root = find_project_root(project_root)
        self.renderer = MermaidRenderer()
        self.validator = MermaidValidator()

    def build(
        self,
        topic: str,
        diagram_type: str = "flowchart",
        output: Path | None = None,
    ) -> DiagramGenerationResult:
        code = self.renderer.render(diagram_type=diagram_type, topic=topic)
        warnings = self.validator.validate(code)
        output_path: Path | None = None
        if output is not None:
            output_path = output if output.is_absolute() else self.project_root / output
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(code, encoding="utf-8")
        return DiagramGenerationResult(code=code, output_path=output_path, warnings=warnings)
