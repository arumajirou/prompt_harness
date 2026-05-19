from __future__ import annotations

from pathlib import Path

from prompt_harness.collectors.base import BaseCollector
from prompt_harness.composer.config_loader import ConfigLoader
from prompt_harness.models import SourceRecord


class StaticDocsCollector(BaseCollector):
    """configs/sources.yamlから固定ソース一覧を読み込む。"""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.loader = ConfigLoader(project_root)

    def collect(self, query: str | None = None, limit: int = 50) -> list[SourceRecord]:
        config = self.loader.load_yaml("configs/sources.yaml")
        records = []
        for item in config.get("sources", []):
            text = f"{item.get('name', '')} {item.get('url', '')} {' '.join(item.get('use_for', []))}"
            if query and query.lower() not in text.lower():
                continue
            records.append(
                SourceRecord(
                    title=item.get("name", item.get("id", "Untitled")),
                    url=item.get("url", ""),
                    source_type=item.get("source_type", "unknown"),
                    summary=" / ".join(item.get("use_for", [])),
                    evidence=item.get("caution", ""),
                    tags=item.get("use_for", []),
                    metrics={"relevance": 0.7, "trend": 0.5},
                )
            )
            if len(records) >= limit:
                break
        return records
