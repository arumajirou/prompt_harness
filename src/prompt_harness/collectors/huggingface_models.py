from __future__ import annotations

from bs4 import BeautifulSoup
import requests

from prompt_harness.collectors.base import BaseCollector
from prompt_harness.models import SourceRecord


class HuggingFaceModelsCollector(BaseCollector):
    """Hugging Face Modelsの簡易収集器。"""

    def __init__(self, pipeline_tag: str | None = None):
        self.pipeline_tag = pipeline_tag

    def collect(self, query: str | None = None, limit: int = 10) -> list[SourceRecord]:
        url = "https://huggingface.co/models"
        if self.pipeline_tag:
            url += f"?pipeline_tag={self.pipeline_tag}"
        response = requests.get(url, timeout=20, headers={"User-Agent": "prompt-harness/0.1"})
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        records: list[SourceRecord] = []
        for link in soup.select("a[href^='/']"):
            href = link.get("href", "")
            if href.count("/") != 2 or href.startswith("/models"):
                continue
            title = href.strip("/")
            if query and query.lower() not in title.lower():
                continue
            records.append(
                SourceRecord(
                    title=title,
                    url=f"https://huggingface.co{href}",
                    source_type="model_repository",
                    summary="Hugging Face Modelsで見つかったモデル候補。",
                    tags=["huggingface", "model", self.pipeline_tag or "all"],
                    metrics={"relevance": 0.65, "trend": 0.6},
                )
            )
            if len(records) >= limit:
                break
        return records
