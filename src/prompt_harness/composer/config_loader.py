from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class ConfigLoader:
    """YAML設定とMarkdownプロンプト部品を読み込む。"""

    def __init__(self, project_root: Path):
        self.project_root = project_root

    def load_yaml(self, relative_path: str | Path) -> dict[str, Any]:
        path = self.project_root / relative_path
        if not path.exists():
            raise FileNotFoundError(f"設定ファイルが見つかりません: {path}")
        with path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file) or {}
        if not isinstance(data, dict):
            raise ValueError(f"YAMLのルートはdictである必要があります: {path}")
        return data

    def load_markdown(self, relative_path: str | Path) -> str:
        path = self.project_root / relative_path
        if not path.exists():
            raise FileNotFoundError(f"Markdownファイルが見つかりません: {path}")
        return path.read_text(encoding="utf-8")

    def load_prompt_parts(self) -> dict[str, str]:
        prompt_dir = self.project_root / "prompts"
        result: dict[str, str] = {}
        for path in sorted(prompt_dir.rglob("*.md")):
            key = str(path.relative_to(prompt_dir)).replace("\\", "/")
            result[key] = path.read_text(encoding="utf-8")
        return result
