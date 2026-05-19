from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from prompt_harness.models import PromptProfile, SourceRecord
from prompt_harness.renderers.mermaid_renderer import MermaidRenderer
from prompt_harness.renderers.plotly_renderer import PlotlyRenderer


class HtmlRenderer:
    """Jinja2でHTML帳票を生成する。"""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.env = Environment(
            loader=FileSystemLoader(str(project_root / "templates")),
            autoescape=select_autoescape(["html", "xml"]),
        )

    def render_report(
        self,
        topic: str,
        summary: str,
        profile: PromptProfile,
        records: list[SourceRecord],
        generated_prompt: str,
    ) -> str:
        template = self.env.get_template("report.html.j2")
        mermaid = MermaidRenderer().flowchart(topic)
        plotly = PlotlyRenderer()
        return template.render(
            topic=topic,
            summary=summary,
            profile=profile,
            records=records,
            generated_prompt=generated_prompt,
            mermaid_code=mermaid,
            source_score_chart=plotly.source_score_bar(records),
            source_scatter_chart=plotly.source_scatter(records),
        )

    def save_report(
        self,
        topic: str,
        summary: str,
        profile: PromptProfile,
        records: list[SourceRecord],
        generated_prompt: str,
        output: Path,
    ) -> Path:
        output.parent.mkdir(parents=True, exist_ok=True)
        html = self.render_report(topic, summary, profile, records, generated_prompt)
        output.write_text(html, encoding="utf-8")
        return output
