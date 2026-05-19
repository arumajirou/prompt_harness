from __future__ import annotations

from prompt_harness.collectors.base import BaseCollector
from prompt_harness.models import SourceRecord


class RedditCollector(BaseCollector):
    """Reddit収集器のプレースホルダー。

    RedditはAPI認証や利用規約への配慮が必要です。
    MVPでは手動メモ・URL入力を推奨し、ここでは設計上の拡張点だけを用意します。
    """

    def collect(self, query: str | None = None, limit: int = 10) -> list[SourceRecord]:
        return [
            SourceRecord(
                title="Reddit manual research placeholder",
                url="https://www.reddit.com/",
                source_type="reddit_discussion",
                summary="Redditは現場感・悩み・流行の仮説生成に使う。",
                evidence="API認証を設定した上で、必要なsubredditと検索語を限定して収集する。",
                tags=["reddit", "community", "placeholder"],
                metrics={"relevance": 0.4, "trend": 0.75},
            )
        ][:limit]
