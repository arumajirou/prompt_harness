from __future__ import annotations

from bs4 import BeautifulSoup
import requests

from prompt_harness.collectors.base import BaseCollector
from prompt_harness.models import SourceRecord


class HuggingFacePapersCollector(BaseCollector):
    """Hugging Face Papers Trendingの簡易収集器。"""

    URL = "https://huggingface.co/papers/trending"

    def collect(self, query: str | None = None, limit: int = 10) -> list[SourceRecord]:
        response = requests.get(self.URL, timeout=20, headers={"User-Agent": "prompt-harness/0.1"})
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        records: list[SourceRecord] = []
        for link in soup.select("a[href^='/papers/']"):
            title = link.get_text(" ", strip=True)
            if not title or len(title) < 8:
                continue
            if query and query.lower() not in title.lower():
                continue
            href = link.get("href", "")
            records.append(
                SourceRecord(
                    title=title,
                    url=f"https://huggingface.co{href}",
                    source_type="huggingface_trending",
                    summary="Hugging Face Papers Trendingで見つかった論文候補。",
                    tags=["huggingface", "papers", "trending"],
                    metrics={"relevance": 0.7, "trend": 0.95},
                )
            )
            if len(records) >= limit:
                break
        return records
