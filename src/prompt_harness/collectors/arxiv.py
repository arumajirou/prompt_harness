from __future__ import annotations

import xml.etree.ElementTree as ET
from urllib.parse import urlencode

import requests

from prompt_harness.collectors.base import BaseCollector
from prompt_harness.models import SourceRecord


class ArxivCollector(BaseCollector):
    """arXiv APIの簡易収集器。arXivは査読済みとは限らない点に注意。"""

    API_URL = "https://export.arxiv.org/api/query"

    def collect(self, query: str | None = None, limit: int = 10) -> list[SourceRecord]:
        search_query = query or "prompt engineering OR large language model"
        params = urlencode({"search_query": f"all:{search_query}", "start": 0, "max_results": limit})
        response = requests.get(f"{self.API_URL}?{params}", timeout=20, headers={"User-Agent": "prompt-harness/0.1"})
        response.raise_for_status()
        root = ET.fromstring(response.text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        records: list[SourceRecord] = []
        for entry in root.findall("atom:entry", ns):
            title = " ".join((entry.findtext("atom:title", default="", namespaces=ns) or "").split())
            summary = " ".join((entry.findtext("atom:summary", default="", namespaces=ns) or "").split())
            url = entry.findtext("atom:id", default="", namespaces=ns) or ""
            records.append(
                SourceRecord(
                    title=title,
                    url=url,
                    source_type="arxiv_preprint",
                    summary=summary[:280],
                    evidence="arXiv APIから取得。査読済みとは限らないため注意。",
                    tags=["arxiv", "paper"],
                    metrics={"relevance": 0.7, "trend": 0.55},
                )
            )
        return records
