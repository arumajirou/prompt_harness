# 要件定義

## 目的

特定サイトを調査し、プロンプト集・図解・HTML帳票を生成するためのプロンプトハーネスを作る。

## 対象ソース

- Hugging Face Papers Trending
- GitHub Trending Python Daily
- Hugging Face Models
- Hugging Face Time Series Forecasting Models
- Reddit
- Claude Prompt Engineering Docs
- OpenAI Codex / Skills / Prompt関連ドキュメント
- arXiv
- Qiita記事
- OpenAI Harness Engineering
- DocBase記事

## 機能要件

1. 調査素材を取り込む。
2. 情報源を分類する。
3. 信頼度をスコア化する。
4. YAML設定からプロンプトを合成する。
5. Mermaidコードを生成する。
6. PlotlyグラフをHTMLへ埋め込む。
7. Jinja2でHTML帳票を生成する。
8. プロンプト・図・帳票を拡張可能にする。

## 非機能要件

- Python 3.11以上。
- 設定ファイル駆動。
- 変更しやすいディレクトリ構成。
- 生成物は `outputs/` に出力。
- ネットワーク取得に失敗しても、手動入力データから帳票生成できる。

## MVP範囲

- YAML設定読み込み
- サンプルデータからHTML帳票生成
- プロンプト合成
- Mermaidコード生成
- Plotlyチャート埋め込み
- 信頼度スコア表示

## 将来拡張

- 実クロール
- API連携
- PDF出力
- Markdown出力
- Slack/Google Drive連携
- 自動評価
- プロンプト改善ログ
