from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(slots=True)
class ModelPromptRule:
    key: str
    label: str
    family: str
    best_for: list[str]
    prompt_rules: list[str]
    structure: str
    reasoning_policy: str
    cache_policy: str = ""
    source_url: str = ""


class ModelPromptRuleBook:
    """モデル別プロンプト方針をYAMLから読み込む。"""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.path = project_root / "configs" / "model_prompt_best_practices.yaml"
        self.data = self._load()

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"common": {}, "models": {}}
        return yaml.safe_load(self.path.read_text(encoding="utf-8")) or {"common": {}, "models": {}}

    def common(self) -> dict[str, Any]:
        return self.data.get("common", {}) or {}

    def model_keys(self) -> list[str]:
        return list((self.data.get("models") or {}).keys())

    def get(self, model_key: str) -> ModelPromptRule:
        models = self.data.get("models") or {}
        raw = models.get(model_key) or models.get("openai_gpt_5_5_thinking") or {}
        return ModelPromptRule(
            key=model_key if model_key in models else "openai_gpt_5_5_thinking",
            label=str(raw.get("label") or model_key),
            family=str(raw.get("family") or "LLM"),
            best_for=[str(x) for x in raw.get("best_for", [])],
            prompt_rules=[str(x) for x in raw.get("prompt_rules", [])],
            structure=str(raw.get("structure") or "markdown_sections"),
            reasoning_policy=str(raw.get("reasoning_policy") or "final_only"),
            cache_policy=str(raw.get("cache_policy") or ""),
            source_url=str(raw.get("source_url") or ""),
        )
