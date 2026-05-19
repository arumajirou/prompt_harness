from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from prompt_harness.composer.config_loader import ConfigLoader
from prompt_harness.composer.prompt_builder import PromptBuilder
from prompt_harness.models import SourceRecord
from prompt_harness.project import find_project_root
from prompt_harness.renderers.html_renderer import HtmlRenderer
from prompt_harness.scoring.trust_score import TrustScorer


@dataclass(slots=True)
class ReportGenerationResult:
    html: str
    output_path: Path
    prompt: str
    records: list[SourceRecord]


class ReportGenerationService:
    """HTML帳票を生成するサービス。"""

    def __init__(self, project_root: Path | None = None):
        self.project_root = find_project_root(project_root)
        self.loader = ConfigLoader(self.project_root)
        self.builder = PromptBuilder(self.project_root)
        self.renderer = HtmlRenderer(self.project_root)

    def load_records(self, input_path: Path) -> tuple[str, str, list[SourceRecord]]:
        resolved = input_path if input_path.is_absolute() else self.project_root / input_path
        data = yaml.safe_load(resolved.read_text(encoding="utf-8")) or {}
        topic = str(data.get("topic", "Untitled"))
        summary = str(data.get("summary", ""))
        records = [SourceRecord.from_dict(item) for item in data.get("records", [])]
        return topic, summary, records

    def score_records(self, records: list[SourceRecord]) -> list[SourceRecord]:
        policy = self.loader.load_yaml("configs/trust_policy.yaml")
        return TrustScorer(policy).apply(records)

    def build(
        self,
        input_path: Path,
        profile_name: str,
        output: Path,
    ) -> ReportGenerationResult:
        topic, summary, records = self.load_records(input_path)
        records = self.score_records(records)
        prompt = self.builder.build(topic=topic, profile_name=profile_name, records=records)
        profile = self.builder.load_profile(profile_name)
        output_path = output if output.is_absolute() else self.project_root / output
        self.renderer.save_report(
            topic=topic,
            summary=summary,
            profile=profile,
            records=records,
            generated_prompt=prompt,
            output=output_path,
        )
        html = output_path.read_text(encoding="utf-8")
        return ReportGenerationResult(html=html, output_path=output_path, prompt=prompt, records=records)
