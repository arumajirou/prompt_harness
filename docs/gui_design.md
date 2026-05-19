# Streamlit GUI改修設計 v0.2

## 方針

既存CLIを壊さず、`app/` にGUI層を追加する。
実処理は `src/prompt_harness/services/` に集約し、CLIとGUIから共通利用する。

## レイヤー

```txt
Streamlit GUI / Typer CLI
  ↓
services/
  ↓
composer / renderers / validators / scoring
  ↓
configs / prompts / templates / outputs
```

## 主要画面

- ホーム
- プロンプト作成
- 調査ソース
- 図解作成
- 帳票作成
- プレビュー・出力

## 追加ファイル

```txt
app/streamlit_app.py
app/components/mermaid.py
app/state/session_keys.py
app/state/state_manager.py
configs/ui.yaml
src/prompt_harness/services/prompt_generation_service.py
src/prompt_harness/services/diagram_generation_service.py
src/prompt_harness/services/report_generation_service.py
src/prompt_harness/services/validation_service.py
```

## 起動

```bash
pip install -e .[dev,gui]
streamlit run app/streamlit_app.py
```
