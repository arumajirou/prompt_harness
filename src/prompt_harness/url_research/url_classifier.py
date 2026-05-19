from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True, slots=True)
class UrlClassification:
    url: str
    source_type: str
    host: str
    path_parts: list[str]
    owner: str | None = None
    repo: str | None = None


class UrlClassifier:
    """URLを調査タイプに分類する。"""

    def classify(self, url: str) -> UrlClassification:
        parsed = urlparse(url.strip())
        host = parsed.netloc.lower().replace("www.", "")
        path_parts = [part for part in parsed.path.split("/") if part]

        if host == "github.com" and len(path_parts) >= 2:
            return UrlClassification(
                url=url,
                source_type="github_repository",
                host=host,
                path_parts=path_parts,
                owner=path_parts[0],
                repo=path_parts[1],
            )
        if host == "huggingface.co":
            if len(path_parts) >= 2 and path_parts[0] in {"papers", "models", "datasets", "spaces"}:
                source_type = f"huggingface_{path_parts[0]}"
            elif len(path_parts) >= 2:
                source_type = "huggingface_model_or_space"
            else:
                source_type = "huggingface_page"
            return UrlClassification(url, source_type, host, path_parts)
        if host.endswith("arxiv.org"):
            return UrlClassification(url, "arxiv_paper", host, path_parts)
        if host.endswith("reddit.com"):
            return UrlClassification(url, "community_discussion", host, path_parts)
        if host in {"platform.openai.com", "developers.openai.com", "help.openai.com", "openai.com"}:
            return UrlClassification(url, "official_docs", host, path_parts)
        if host in {"docs.anthropic.com", "platform.claude.com"}:
            return UrlClassification(url, "official_docs", host, path_parts)
        return UrlClassification(url, "generic_web_page", host, path_parts)
