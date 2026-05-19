from __future__ import annotations

from prompt_harness.models import SourceRecord


class TrustScorer:
    """情報源の種類と補助メトリクスから信頼度を計算する。"""

    def __init__(self, policy: dict):
        self.weights = policy.get("source_weights", {})

    def score(self, record: SourceRecord) -> float:
        base = float(self.weights.get(record.source_type, self.weights.get("unknown", 0.2)))
        relevance = float(record.metrics.get("relevance", 0.5))
        trend = float(record.metrics.get("trend", 0.5))

        # 信頼度は情報源の重みを中心に、関連度とトレンド性を少し加味する。
        score = (base * 0.75) + (relevance * 0.20) + (trend * 0.05)
        return round(min(max(score, 0.0), 1.0), 3)

    def apply(self, records: list[SourceRecord]) -> list[SourceRecord]:
        for record in records:
            record.trust_score = self.score(record)
        return records
