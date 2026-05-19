from __future__ import annotations

from prompt_harness.url_research.models import UrlFact
from prompt_harness.url_research.url_classifier import UrlClassification


class FactCheckPolicy:
    """簡易ファクトチェック方針。事実・主張・不確実情報を分ける。"""

    SOURCE_BASE_TRUST = {
        "github_repository": 0.82,
        "official_docs": 0.88,
        "huggingface_model_or_space": 0.74,
        "huggingface_models": 0.74,
        "huggingface_papers": 0.70,
        "arxiv_paper": 0.68,
        "community_discussion": 0.38,
        "generic_web_page": 0.45,
    }

    def trust_score(self, classification: UrlClassification, verified: list[UrlFact], risks: list[str]) -> float:
        score = self.SOURCE_BASE_TRUST.get(classification.source_type, 0.45)
        score += min(len(verified), 8) * 0.015
        score -= min(len(risks), 5) * 0.035
        return round(min(max(score, 0.0), 1.0), 3)

    def generic_risks(self, classification: UrlClassification) -> list[str]:
        if classification.source_type == "community_discussion":
            return ["コミュニティ投稿は仮説生成用です。最終判断は公式情報・実装・一次資料で確認してください。"]
        if classification.source_type == "arxiv_paper":
            return ["arXivはプレプリント（査読前の可能性がある論文）を含みます。査読済みとは限りません。"]
        if classification.source_type == "generic_web_page":
            return ["一般Webページです。著者、更新日、引用元、再現性を確認してください。"]
        return []
