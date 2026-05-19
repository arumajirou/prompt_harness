from __future__ import annotations

from prompt_harness.url_research.models import UrlResearchResult


class UrlResearchDiagramBuilder:
    """URL調査結果からMermaid図を作る。"""

    def build(self, result: UrlResearchResult) -> str:
        safe_title = self._safe(result.plain_title or result.title)
        first_step = self._safe(result.how_it_works[0]) if result.how_it_works else "一次情報を取得"
        second_step = self._safe(result.how_it_works[1]) if len(result.how_it_works) > 1 else "根拠を分離"
        risk_node = "リスク確認あり" if result.risks else "大きな警告なし"
        return f"""flowchart TD
    A[URL入力] --> B[分類: {self._safe(result.source_type)}]
    B --> C[一次情報: {safe_title}]
    C --> D[確認済み事実]
    C --> E[作者主張]
    C --> F[注意点・リスク]
    D --> G[初心者向けの直感的説明]
    E --> H[自分の環境で検証]
    F --> H
    G --> I[使い方の流れ: {first_step}]
    I --> J[{second_step}]
    H --> K[導入判断]
    J --> K
    K --> L[{risk_node} / 信頼度 {result.trust_score:.2f}]
"""

    def _safe(self, text: str) -> str:
        return text.replace("[", "(").replace("]", ")").replace("\n", " ").replace(":", "：")[:90]
