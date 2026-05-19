from __future__ import annotations

from pathlib import Path

import yaml


class PromptStrategyGuide:
    """モデル別プロンプト手法をレポート品質ルールとして読み込む。"""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.path = project_root / "configs" / "model_prompt_best_practices.yaml"
        self.data = self._load()

    def _load(self) -> dict:
        if not self.path.exists():
            return {"common": {}, "models": {}}
        return yaml.safe_load(self.path.read_text(encoding="utf-8")) or {"common": {}, "models": {}}

    def notes_for(self, model_key: str = "openai_gpt_5_5_thinking") -> list[str]:
        common = self.data.get("common", {})
        models = self.data.get("models", {})
        selected = models.get(model_key) or models.get("openai_gpt_5_5_thinking") or {}
        notes: list[str] = []
        notes.extend((common.get("output_contract") or common.get("prompt_output_contract") or [])[:4])
        notes.extend(selected.get("prompt_rules", [])[:5])
        return [str(note) for note in notes if str(note).strip()]

    def model_options(self) -> list[str]:
        return list((self.data.get("models") or {}).keys())
