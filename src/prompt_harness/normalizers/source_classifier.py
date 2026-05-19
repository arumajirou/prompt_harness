from __future__ import annotations


class SourceClassifier:
    """URLから情報源種別を推定する。"""

    def classify(self, url: str) -> str:
        lower = url.lower()
        if "openai.com" in lower or "platform.claude.com" in lower or "docs.anthropic.com" in lower:
            return "official_docs"
        if "arxiv.org" in lower:
            return "arxiv_preprint"
        if "github.com" in lower:
            return "github_repository"
        if "huggingface.co/models" in lower:
            return "model_repository"
        if "huggingface.co/papers" in lower:
            return "huggingface_trending"
        if "reddit.com" in lower:
            return "reddit_discussion"
        if "qiita.com" in lower:
            return "personal_blog"
        return "unknown"
