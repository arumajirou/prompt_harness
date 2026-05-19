# URL Prompt Generator Design v0.5

## 目的

この機能は、指定URLの調査レポートを直接生成するものではありません。指定URLを GPT-5.5 Thinking、GPT-5.4 Thinking、Claude、Gemini、Grok、Qwen などのLLMへ渡し、各モデルが高品質な調査・ファクトチェック・初心者向け解説を実行できるように、モデル別プロンプトを生成します。

## 基本フロー

```mermaid
flowchart TD
    A[URL入力] --> B[URL種別の軽い分類]
    B --> C[共通ファクトチェック方針を読み込み]
    C --> D[モデル別プロンプト方針を読み込み]
    D --> E[モデルごとに構造を切替]
    E --> F[Markdownプロンプト生成]
    F --> G[HTML/JSON/ZIP出力]
```

## 責務分離

| 層 | ファイル | 役割 |
|---|---|---|
| UI | `app/streamlit_app.py` | URL、モデル、深度、対象読者、制約を選択 |
| CLI | `src/prompt_harness/main.py` | `url-prompt` コマンド |
| Service | `src/prompt_harness/services/url_prompt_service.py` | リクエストを組み立てて生成処理を呼ぶ |
| Generator | `src/prompt_harness/url_prompt/prompt_generator.py` | モデル別プロンプト本文を作る |
| RuleBook | `src/prompt_harness/url_prompt/model_prompt_rules.py` | YAMLからモデル別ベストプラクティスを読む |
| Export | `src/prompt_harness/url_prompt/package_builder.py` | Markdown/HTML/JSON/ZIP保存 |

## 出力物

- `openai_gpt_5_5_thinking.md`
- `openai_gpt_5_4_thinking.md`
- `claude.md`
- `gemini.md`
- `grok.md`
- `qwen.md`
- `url_prompt_package.html`
- `url_prompt_package.json`
- `url_prompt_package.zip`

## モデル別の違い

| モデル | 設計 |
|---|---|
| GPT-5.5 Thinking | 短く成果物優先。内部推論ではなく最終出力契約を強く指定 |
| GPT-5.4 Thinking | 出力契約をやや具体化し、章立てを明示 |
| Claude | XMLタグで role / model_guidance / task / important を分離 |
| Gemini | 簡潔・直接的にし、大きな入力の最後に具体的な実行タスクを置く |
| Grok | 静的指示を前方に置き、取得時刻・事実/意見/推測分離を強調 |
| Qwen | `/think` を明示し、複雑調査では分解、最終回答のみ返すよう指示 |

## 今後の拡張

- 実際のAPI呼び出しによるモデル別回答生成
- 回答品質の自動評価
- URLごとのFew-shot例追加
- 日本語/英語/中国語の出力切替
- MCPツールやブラウザ検索の使用方針テンプレート
