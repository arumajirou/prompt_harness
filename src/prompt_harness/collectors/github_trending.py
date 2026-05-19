from __future__ import annotations

from bs4 import BeautifulSoup
import requests

from prompt_harness.collectors.base import BaseCollector
from prompt_harness.models import SourceRecord


class GitHubTrendingCollector(BaseCollector):
    """GitHub Trendingの簡易収集器。利用時はGitHubの利用規約とアクセス頻度に注意。"""

    URL = "https://github.com/trending/python?since=daily"

    def collect(self, query: str | None = None, limit: int = 10) -> list[SourceRecord]:
        response = requests.get(self.URL, timeout=20, headers={"User-Agent": "prompt-harness/0.1"})
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        records: list[SourceRecord] = []
        for article in soup.select("article.Box-row"):
            title_tag = article.select_one("h2 a")
            if not title_tag:
                continue
            repo = " ".join(title_tag.get_text(" ", strip=True).split())
            if query and query.lower() not in repo.lower():
                continue
            href = title_tag.get("href", "")
            desc_tag = article.select_one("p")
            desc = desc_tag.get_text(" ", strip=True) if desc_tag else ""
            records.append(
                SourceRecord(
                    title=repo,
                    url=f"https://github.com{href}",
                    source_type="github_repository",
                    summary=desc,
                    tags=["github", "python", "trending"],
                    metrics={"relevance": 0.75, "trend": 0.9},
                )
            )
            if len(records) >= limit:
                break
        return records
