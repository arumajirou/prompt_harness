from __future__ import annotations

from urllib.parse import urlparse

from prompt_harness.url_prompt.models import UrlTarget


class UrlTargetBuilder:
    """URLを、LLMプロンプトに埋め込むための軽い文脈へ変換する。"""

    def build_many(self, urls: list[str]) -> list[UrlTarget]:
        return [self.build(url) for url in urls if url.strip()]

    def build(self, url: str) -> UrlTarget:
        parsed = urlparse(url.strip())
        host = parsed.netloc.lower()
        path_parts = [part for part in parsed.path.split("/") if part]
        source_type = self._classify(host, path_parts)
        owner = repo = ""
        if source_type == "github_repository" and len(path_parts) >= 2:
            owner, repo = path_parts[0], path_parts[1]
        label = self._label(url, source_type, owner, repo, host)
        return UrlTarget(url=url.strip(), source_type=source_type, host=host, owner=owner, repo=repo, label=label)

    def _classify(self, host: str, path_parts: list[str]) -> str:
        if host == "github.com" and len(path_parts) >= 2:
            return "github_repository"
        if host.endswith("huggingface.co") and path_parts[:1] == ["papers"]:
            return "huggingface_papers"
        if host.endswith("huggingface.co") and len(path_parts) >= 2:
            return "huggingface_model_or_dataset"
        if "arxiv.org" in host:
            return "arxiv_paper"
        if "reddit.com" in host:
            return "community_discussion"
        if any(domain in host for domain in ["docs.", "developers.", "platform.", "ai.google.dev", "docs.x.ai", "readthedocs.io"]):
            return "official_docs"
        return "web_page"

    def _label(self, url: str, source_type: str, owner: str, repo: str, host: str) -> str:
        if source_type == "github_repository" and owner and repo:
            return f"{owner}/{repo}"
        if host:
            return host
        return url
