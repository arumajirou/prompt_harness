from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class SourceRecord:
    """調査ソース1件を表すデータモデル。"""

    title: str
    url: str
    source_type: str = "unknown"
    summary: str = ""
    evidence: str = ""
    tags: list[str] = field(default_factory=list)
    metrics: dict[str, float] = field(default_factory=dict)
    trust_score: float = 0.0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SourceRecord":
        return cls(
            title=str(data.get("title", "Untitled")),
            url=str(data.get("url", "")),
            source_type=str(data.get("source_type", "unknown")),
            summary=str(data.get("summary", "")),
            evidence=str(data.get("evidence", "")),
            tags=list(data.get("tags", []) or []),
            metrics={k: float(v) for k, v in (data.get("metrics", {}) or {}).items()},
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "url": self.url,
            "source_type": self.source_type,
            "summary": self.summary,
            "evidence": self.evidence,
            "tags": self.tags,
            "metrics": self.metrics,
            "trust_score": self.trust_score,
        }


@dataclass(slots=True)
class PromptProfile:
    """プロンプト生成方針。"""

    name: str
    label: str
    explanation_depth: str
    tone: str
    diagrams: list[str]
    research_mode: str
    output_style: str
    validation_level: str

    @classmethod
    def from_dict(cls, name: str, data: dict[str, Any]) -> "PromptProfile":
        return cls(
            name=name,
            label=str(data.get("label", name)),
            explanation_depth=str(data.get("explanation_depth", "basic")),
            tone=str(data.get("tone", "clear")),
            diagrams=list(data.get("diagrams", []) or []),
            research_mode=str(data.get("research_mode", "light")),
            output_style=str(data.get("output_style", "report")),
            validation_level=str(data.get("validation_level", "standard")),
        )
