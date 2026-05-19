from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from jinja2 import Environment, FileSystemLoader, select_autoescape

from prompt_harness.url_research.models import UrlResearchResult


class UrlReportBuilder:
    """URL調査結果をHTML/Markdown/JSONに出力する。"""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.env = Environment(
            loader=FileSystemLoader(str(project_root / "templates")),
            autoescape=select_autoescape(["html", "xml"]),
        )

    def render_html(self, results: Iterable[UrlResearchResult], title: str = "URL Research Report") -> str:
        template = self.env.get_template("url_report.html.j2")
        return template.render(title=title, results=list(results))

    def save_html(self, results: list[UrlResearchResult], output: Path, title: str = "URL Research Report") -> Path:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(self.render_html(results, title), encoding="utf-8")
        return output

    def save_json(self, results: list[UrlResearchResult], output: Path) -> Path:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            json.dumps([result.to_dict() for result in results], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return output

    def save_markdown(self, results: list[UrlResearchResult], output: Path) -> Path:
        output.parent.mkdir(parents=True, exist_ok=True)
        sections: list[str] = ["# URL Research Report\n"]
        for result in results:
            sections.append(f"## {result.title}\n")
            sections.append(f"- URL: {result.url}")
            sections.append(f"- 種別: {result.source_type}")
            sections.append(f"- 信頼度: {result.trust_score:.3f}")
            sections.append(f"- 鮮度: {result.freshness_score:.3f}\n")
            sections.append(f"### これは何か\n{result.essence or result.summary_short}\n")
            sections.append(f"### 初心者向け説明\n{result.beginner_explanation}\n")
            sections.append("### 何が便利か")
            for item in result.why_it_matters:
                sections.append(f"- {item}")
            sections.append("\n### どう動くか")
            for idx, step in enumerate(result.how_it_works, start=1):
                sections.append(f"{idx}. {step}")
            sections.append(f"\n### 技術者向け説明\n{result.technical_explanation}\n")
            sections.append(f"### 導入判断\n{result.decision_guide}\n")
            sections.append("### 確認済み事実")
            for fact in result.verified_facts:
                sections.append(f"- {fact.label}: {fact.value} ({fact.source})")
            sections.append("\n### 作者・運営者の主張")
            if result.author_claims:
                for claim in result.author_claims:
                    sections.append(f"- {claim.value} ({claim.source})")
            else:
                sections.append("- 抽出された作者主張はありません。")
            sections.append("\n### 注意点")
            if result.risks:
                for risk in result.risks:
                    sections.append(f"- {risk}")
            else:
                sections.append("- 大きな注意点は検出されていません。")
            sections.append("\n### 検証チェックリスト")
            for item in result.verification_checklist:
                sections.append(f"- {item}")
            sections.append("\n### モデル別プロンプト方針")
            for note in result.prompt_strategy_notes:
                sections.append(f"- {note}")
            sections.append("\n### Mermaid図\n```mermaid\n" + result.diagram_mermaid + "\n```\n")
        output.write_text("\n".join(sections), encoding="utf-8")
        return output
