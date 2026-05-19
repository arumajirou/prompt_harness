from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


@dataclass(slots=True)
class FetchResult:
    url: str
    status_code: int | None
    title: str
    text: str
    final_url: str
    error: str = ""


class UrlFetcher:
    """HTMLページを安全に短く取得する。"""

    def __init__(self, timeout: int = 20, max_chars: int = 12000):
        self.timeout = timeout
        self.max_chars = max_chars
        self.headers = {
            "User-Agent": "prompt-harness-url-research/0.3 (+local research tool)",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }

    def fetch(self, url: str) -> FetchResult:
        try:
            response = requests.get(url, timeout=self.timeout, headers=self.headers)
            response.raise_for_status()
            content_type = response.headers.get("content-type", "")
            if "text/html" not in content_type and "application/xhtml" not in content_type:
                return FetchResult(
                    url=url,
                    status_code=response.status_code,
                    title=urlparse(url).netloc,
                    text=response.text[: self.max_chars],
                    final_url=response.url,
                )
            soup = BeautifulSoup(response.text, "html.parser")
            for tag in soup(["script", "style", "noscript", "svg"]):
                tag.decompose()
            title = (soup.title.string if soup.title and soup.title.string else "").strip()
            text = " ".join(soup.get_text(" ").split())[: self.max_chars]
            return FetchResult(url, response.status_code, title or url, text, response.url)
        except Exception as exc:  # noqa: BLE001 - GUIで止めず警告化するため
            return FetchResult(url=url, status_code=None, title=url, text="", final_url=url, error=str(exc))
