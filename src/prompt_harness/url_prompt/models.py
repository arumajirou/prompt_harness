from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Literal

PromptDepth = Literal["quick", "standard", "deep", "comprehensive"]
Audience = Literal["beginner", "engineer", "manager", "researcher", "mixed"]
EvidenceMode = Literal["strict", "balanced", "exploratory"]


@dataclass(slots=True)
class UrlTarget:
    """プロンプトに渡すURL 1件分の最小文脈。"""

    url: str
    source_type: str
    host: str
    owner: str = ""
    repo: str = ""
    label: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class UrlPromptRequest:
    """URLを調査対象としてLLMへ渡すためのプロンプト生成リクエスト。"""

    urls: list[str]
    models: list[str]
    objective: str = "指定URLを網羅的・体系的・段階的・探索的・横断的に調査し、初心者にも直感的に理解できる解説を作る。"
    depth: PromptDepth = "deep"
    audience: Audience = "beginner"
    language: str = "ja"
    evidence_mode: EvidenceMode = "strict"
    enable_web_research: bool = True
    include_mermaid: bool = True
    include_plotly_plan: bool = True
    include_fact_check_matrix: bool = True
    include_output_json: bool = True
    custom_instructions: str = ""


@dataclass(slots=True)
class GeneratedUrlPrompt:
    """モデル別に生成されたプロンプト。"""

    model_key: str
    model_label: str
    family: str
    prompt: str
    system_prompt: str = ""
    developer_prompt: str = ""
    user_prompt: str = ""
    notes: list[str] = field(default_factory=list)
    output_path: Path | None = None

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        if self.output_path is not None:
            result["output_path"] = str(self.output_path)
        return result


@dataclass(slots=True)
class UrlPromptPackage:
    """複数モデル向けプロンプトパッケージ。"""

    request: UrlPromptRequest
    targets: list[UrlTarget]
    prompts: list[GeneratedUrlPrompt]
    output_dir: Path | None = None
    html_path: Path | None = None
    json_path: Path | None = None
    zip_path: Path | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "request": asdict(self.request),
            "targets": [target.to_dict() for target in self.targets],
            "prompts": [prompt.to_dict() for prompt in self.prompts],
            "output_dir": str(self.output_dir) if self.output_dir else None,
            "html_path": str(self.html_path) if self.html_path else None,
            "json_path": str(self.json_path) if self.json_path else None,
            "zip_path": str(self.zip_path) if self.zip_path else None,
        }
