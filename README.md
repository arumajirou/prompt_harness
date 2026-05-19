# Prompt Harness

調査ソース、設定ファイル、プロンプト部品、図解テンプレートを組み合わせて、
**プロンプト集・HTML帳票・Mermaid図・Plotly図**を生成するPython製MVPです。

## 目的

このプロジェクトは、以下の流れを標準化します。

```mermaid
flowchart LR
  A[調査ソース] --> B[正規化データ]
  B --> C[信頼度スコア]
  C --> D[設定ファイル]
  D --> E[プロンプト合成]
  E --> F[HTML帳票]
  E --> G[Mermaid図]
  E --> H[Plotly図]
```

## セットアップ

```bash
cd /path/to/prompt_harness
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

Windows PowerShellの場合:

```powershell
cd C:\path\to\prompt_harness
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev]
```


## Streamlit GUIの起動

GUIを使う場合は、追加依存関係を入れてから起動します。

```bash
cd /path/to/prompt_harness
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev,gui]
streamlit run app/streamlit_app.py
```

WSLでブラウザを開く場合は、Streamlitが表示する `http://localhost:8501` をWindows側ブラウザで開いてください。

GUIでできること:

- プロファイル選択
- 調査ソース選択
- プロンプト生成
- Mermaid図生成とプレビュー
- HTML帳票生成とダウンロード

## サンプル帳票の生成

```bash
prompt-harness report \
  --input examples/sample_research.yaml \
  --profile deep_research \
  --output outputs/reports/sample_report.html
```

## プロンプトのみ生成

```bash
prompt-harness build-prompt \
  --topic "Hugging Face PapersとGitHub TrendingからAI開発トレンドを調査する" \
  --profile deep_research \
  --output outputs/prompts/deep_research_prompt.md
```

## Mermaid図のみ生成

```bash
prompt-harness diagram \
  --diagram-type flowchart \
  --topic "調査からHTML帳票出力までの処理" \
  --output outputs/diagrams/research_flow.mmd
```

## 主要ディレクトリ

| パス | 役割 |
|---|---|
| `configs/` | ソース、信頼度、出力形式、説明スタイルなどの設定 |
| `prompts/` | 再利用可能なプロンプト部品 |
| `skills/` | ハーネスエンジニアリング用の手順書 |
| `src/prompt_harness/` | Python実装 |
| `templates/` | HTML帳票用Jinja2テンプレート |
| `examples/` | サンプル入力 |
| `outputs/` | 生成物 |
| `docs/` | 要件定義・詳細設計 |

## 設計思想

- `AGENTS.md` は入口・地図として使う
- 詳細な判断基準は `docs/` と `skills/` に分離する
- 長大な単一プロンプトではなく、設定ファイルと部品を合成する
- Redditなどのコミュニティ情報は仮説生成に使い、事実確認は公式・論文・実装で行う
- MermaidとPlotlyを分け、静的図とインタラクティブ図を目的別に扱う

## 次に拡張しやすい箇所

- `src/prompt_harness/collectors/` に実クロール処理を追加
- `configs/prompt_profiles.yaml` に新しいプロンプト型を追加
- `templates/report.html.j2` を改修して帳票デザインを変更
- `skills/` に作業手順を追加してAIエージェントから再利用

## URL Research Harness

任意URLを入力し、URL分類、一次情報取得、ファクト分離、初心者向け解説、Mermaid図解、HTML帳票を生成できます。

### URL調査CLI

```bash
prompt-harness url-research \
  https://github.com/soxoj/maigret \
  https://github.com/tirth8205/code-review-graph \
  --output-html outputs/reports/url_research_report.html \
  --output-md outputs/prompts/url_research_report.md \
  --output-json outputs/reports/url_research_report.json
```

ネットワーク取得を行わず、URL分類だけで動作確認する場合です。

```bash
prompt-harness url-research \
  https://github.com/soxoj/maigret \
  https://github.com/tirth8205/code-review-graph \
  --offline
```

### Streamlit GUI

```bash
streamlit run app/streamlit_app.py
```

GUIの「URL調査」タブで、1行1URLで入力し、HTML / Markdown レポートをダウンロードできます。

## v0.4: URL調査レポート品質改善

旧版のURL調査レポートはREADMEの説明をそのまま本文に使いがちでした。v0.4では、以下を追加して、初心者にも判断しやすいアプリ型レポートに改善しています。

- `configs/model_prompt_best_practices.yaml`: GPT-5.5/5.4 Thinking、Claude、Gemini、Grok、Qwen向けのプロンプト方針
- `docs/report_quality_design.md`: レポート品質改善設計
- `src/prompt_harness/url_research/prompt_strategy.py`: モデル別プロンプト方針の読み込み
- URL調査レポートに「これは何か」「どう動くか」「導入判断」「検証チェックリスト」「モデル別プロンプト方針」を追加

例:

```bash
prompt-harness url-research \
  https://github.com/soxoj/maigret \
  https://github.com/tirth8205/code-review-graph \
  --prompt-model openai_gpt_5_5_thinking \
  --output-html outputs/reports/url_research_report.html \
  --output-md outputs/prompts/url_research_report.md \
  --output-json outputs/reports/url_research_report.json
```

GUIでは「URL調査」タブの「プロンプト方針」から、`openai_gpt_5_5_thinking` / `openai_gpt_5_4_thinking` / `claude` / `gemini` / `grok` / `qwen` を選べます。


## URL Prompt Generator v0.5

`url-prompt` は、指定URLの調査レポートを直接作るのではなく、GPT-5.5 Thinking、GPT-5.4 Thinking、Claude、Gemini、Grok、Qwen などへ貼り付けるためのモデル別プロンプトを生成します。

```bash
prompt-harness url-prompt   https://github.com/soxoj/maigret   https://github.com/tirth8205/code-review-graph   --model openai_gpt_5_5_thinking   --model claude   --model gemini   --output-dir outputs/prompts/url_prompt_package   --bundle-name url_prompt_package
```

出力される主なファイルです。

```txt
outputs/prompts/url_prompt_package/openai_gpt_5_5_thinking.md
outputs/prompts/url_prompt_package/claude.md
outputs/prompts/url_prompt_package/gemini.md
outputs/prompts/url_prompt_package/url_prompt_package.html
outputs/prompts/url_prompt_package/url_prompt_package.json
outputs/prompts/url_prompt_package.zip
```

Streamlit GUIでは「URLプロンプト生成」タブから、URL、対象モデル、調査深度、対象読者、ファクトチェック厳格度、Mermaid/Plotly指定を選択できます。
