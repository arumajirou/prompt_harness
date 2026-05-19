from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class UrlFact:
    """ファクトチェック用の短い根拠メモ。"""

    label: str
    value: str
    source: str
    confidence: str = "medium"

    def to_dict(self) -> dict[str, str]:
        return {
            "label": self.label,
            "value": self.value,
            "source": self.source,
            "confidence": self.confidence,
        }


@dataclass(slots=True)
class UrlResearchResult:
    """URL 1件分の調査結果。"""

    url: str
    title: str
    source_type: str
    summary_short: str
    beginner_explanation: str
    technical_explanation: str
    verified_facts: list[UrlFact] = field(default_factory=list)
    author_claims: list[UrlFact] = field(default_factory=list)
    uncertain_claims: list[UrlFact] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    use_cases: list[str] = field(default_factory=list)
    install_commands: list[str] = field(default_factory=list)
    diagram_mermaid: str = ""
    trust_score: float = 0.0
    freshness_score: float = 0.0
    references: list[str] = field(default_factory=list)
    raw_metadata: dict[str, Any] = field(default_factory=dict)

    # v0.4: README貼り替え型ではなく、判断支援型レポートにするための項目。
    plain_title: str = ""
    essence: str = ""
    mental_model: str = ""
    why_it_matters: list[str] = field(default_factory=list)
    how_it_works: list[str] = field(default_factory=list)
    target_users: list[str] = field(default_factory=list)
    decision_guide: str = ""
    verification_checklist: list[str] = field(default_factory=list)
    prompt_strategy_notes: list[str] = field(default_factory=list)
    quality_warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "url": self.url,
            "title": self.title,
            "source_type": self.source_type,
            "summary_short": self.summary_short,
            "beginner_explanation": self.beginner_explanation,
            "technical_explanation": self.technical_explanation,
            "verified_facts": [fact.to_dict() for fact in self.verified_facts],
            "author_claims": [fact.to_dict() for fact in self.author_claims],
            "uncertain_claims": [fact.to_dict() for fact in self.uncertain_claims],
            "risks": self.risks,
            "use_cases": self.use_cases,
            "install_commands": self.install_commands,
            "diagram_mermaid": self.diagram_mermaid,
            "trust_score": self.trust_score,
            "freshness_score": self.freshness_score,
            "references": self.references,
            "raw_metadata": self.raw_metadata,
            "plain_title": self.plain_title,
            "essence": self.essence,
            "mental_model": self.mental_model,
            "why_it_matters": self.why_it_matters,
            "how_it_works": self.how_it_works,
            "target_users": self.target_users,
            "decision_guide": self.decision_guide,
            "verification_checklist": self.verification_checklist,
            "prompt_strategy_notes": self.prompt_strategy_notes,
            "quality_warnings": self.quality_warnings,
        }
