from __future__ import annotations

from pathlib import Path


class MermaidRenderer:
    """Mermaidコードを生成・保存する。"""

    def render(self, diagram_type: str, topic: str) -> str:
        if diagram_type == "sequence":
            return self.sequence(topic)
        if diagram_type == "gantt":
            return self.gantt(topic)
        if diagram_type == "mindmap":
            return self.mindmap(topic)
        return self.flowchart(topic)

    def save(self, diagram_type: str, topic: str, output: Path) -> Path:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(self.render(diagram_type, topic), encoding="utf-8")
        return output

    def flowchart(self, topic: str) -> str:
        return f"""flowchart LR
  A[調査テーマ: {self._safe(topic)}] --> B[ソース収集]
  B --> C[正規化]
  C --> D[信頼度評価]
  D --> E[プロンプト合成]
  E --> F[Mermaid図解]
  E --> G[Plotly可視化]
  F --> H[HTML帳票]
  G --> H
""".strip() + "\n"

    def sequence(self, topic: str) -> str:
        return f"""sequenceDiagram
  participant U as ユーザー
  participant C as CLI
  participant P as PromptBuilder
  participant R as Renderer
  U->>C: テーマ入力: {self._safe(topic)}
  C->>P: 設定とプロンプト部品を読み込み
  P-->>C: 合成プロンプト
  C->>R: 図解とHTMLを生成
  R-->>U: 帳票出力
""".strip() + "\n"

    def gantt(self, topic: str) -> str:
        return f"""gantt
  title {self._safe(topic)} 実装計画
  dateFormat  YYYY-MM-DD
  section 設計
  要件定義           :a1, 2026-05-03, 2d
  詳細設計           :a2, after a1, 2d
  section 実装
  設定ファイル        :b1, after a2, 2d
  プロンプト合成      :b2, after b1, 3d
  HTML帳票           :b3, after b2, 2d
  section 検証
  サンプル生成        :c1, after b3, 1d
  改善               :c2, after c1, 2d
""".strip() + "\n"

    def mindmap(self, topic: str) -> str:
        return f"""mindmap
  root(({self._safe(topic)}))
    調査
      公式ドキュメント
      論文
      GitHub
      Hugging Face
      Reddit
    生成
      プロンプト
      Mermaid
      Plotly
      HTML
    検証
      信頼度
      鮮度
      再現性
""".strip() + "\n"

    def _safe(self, text: str) -> str:
        return text.replace("\n", " ").replace("\r", " ").replace('"', "'")[:80]
