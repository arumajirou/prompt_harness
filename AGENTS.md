# AGENTS.md

このリポジトリは、調査・プロンプト合成・図解・HTML帳票生成を行うプロンプトハーネスです。

## 基本方針

- 入口は短く、詳細は `docs/` と `skills/` に分ける。
- 設定は `configs/` に集約し、コードへ直接ベタ書きしない。
- 生成プロンプトは、役割・目的・文脈・制約・出力形式・検証条件を分ける。
- 事実確認が必要な情報は、信頼度の高い情報源を優先する。
- Redditや個人ブログは仮説生成として扱い、最終根拠にしない。

## 実行コマンド

```bash
pip install -e .[dev]
pytest
prompt-harness report --input examples/sample_research.yaml --profile deep_research --output outputs/reports/sample_report.html
```

## 実装ルール

- Python 3.11以上を前提とする。
- 主要な入出力は `Path` で扱う。
- YAML設定を変更すれば挙動が変わる構造を保つ。
- HTML出力はJinja2テンプレートを通す。
- Mermaidはまず `.mmd` とHTML埋め込みを優先し、CLIコンパイルは外部依存として扱う。

## 変更時の確認

- `pytest` が通ること。
- サンプルHTMLが生成できること。
- 生成プロンプトに、役割・目的・出力形式・検証条件が含まれること。
