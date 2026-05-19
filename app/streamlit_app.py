from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import streamlit as st
import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC = PROJECT_ROOT / "src"
for path in [PROJECT_ROOT, SRC]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app.components.mermaid import render_mermaid
from prompt_harness.composer.config_loader import ConfigLoader
from prompt_harness.services.diagram_generation_service import DiagramGenerationService
from prompt_harness.services.prompt_generation_service import PromptGenerationService
from prompt_harness.services.report_generation_service import ReportGenerationService
from prompt_harness.services.url_prompt_service import UrlPromptService
from prompt_harness.services.validation_service import ValidationService


def load_ui_config() -> dict:
    path = PROJECT_ROOT / "configs" / "ui.yaml"
    if not path.exists():
        return {"app": {"title": "Prompt Harness GUI", "layout": "wide", "default_profile": "deep_research"}}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


ui_config = load_ui_config()
st.set_page_config(
    page_title=ui_config.get("app", {}).get("title", "Prompt Harness GUI"),
    layout=ui_config.get("app", {}).get("layout", "wide"),
)

loader = ConfigLoader(PROJECT_ROOT)
prompt_service = PromptGenerationService(PROJECT_ROOT)
diagram_service = DiagramGenerationService(PROJECT_ROOT)
report_service = ReportGenerationService(PROJECT_ROOT)
validation_service = ValidationService()
url_prompt_service = UrlPromptService(PROJECT_ROOT)

profiles = prompt_service.list_profiles()
ui_options = ui_config.get("default_options", {})
model_options = url_prompt_service.model_options() or ["openai_gpt_5_5_thinking"]

st.title("Prompt Harness GUI")
st.caption("指定URLを調査するためのレポートではなく、各LLMへ渡す高品質プロンプトを生成します。")

with st.sidebar:
    st.header("共通設定")
    st.code(str(PROJECT_ROOT), language="text")
    st.divider()
    st.caption("CLIも利用できます。")
    st.code("prompt-harness url-prompt --help", language="bash")


tab_url_prompt, tab_prompt, tab_diagram, tab_report, tab_export = st.tabs(
    ["URLプロンプト生成", "汎用プロンプト", "図解作成", "帳票作成", "プレビュー・出力"]
)

with tab_url_prompt:
    st.subheader("URLを各モデルへ渡すためのプロンプトを生成")
    st.info("この画面は調査結果を作るのではなく、GPT-5.5 Thinking / GPT-5.4 Thinking / Claude / Gemini / Grok / Qwen に貼り付けるためのプロンプトを作ります。")

    urls_text = st.text_area(
        "対象URL（1行1URL）",
        value="https://github.com/soxoj/maigret\nhttps://github.com/tirth8205/code-review-graph",
        height=120,
    )
    selected_models = st.multiselect(
        "生成するモデル別プロンプト",
        model_options,
        default=[m for m in ["openai_gpt_5_5_thinking", "claude", "gemini"] if m in model_options],
    )
    objective = st.text_area(
        "モデルに実行させる目的",
        value="指定URLを網羅的・体系的・段階的・探索的・横断的に最新情報も含めてファクトチェックし、初心者にも直感的に理解できる解説を作成する。",
        height=100,
    )
    col1, col2, col3 = st.columns(3)
    with col1:
        depth = st.selectbox("調査深度", ["quick", "standard", "deep", "comprehensive"], index=2)
    with col2:
        audience = st.selectbox("対象読者", ["beginner", "engineer", "manager", "researcher", "mixed"], index=0)
    with col3:
        evidence_mode = st.selectbox("証拠厳格度", ["strict", "balanced", "exploratory"], index=0)

    col4, col5, col6 = st.columns(3)
    with col4:
        enable_web = st.checkbox("Web調査を要求", value=True)
    with col5:
        include_mermaid = st.checkbox("Mermaid図解を要求", value=True)
    with col6:
        include_plotly = st.checkbox("Plotly案を要求", value=True)

    custom_instruction = st.text_area(
        "追加指示",
        value="事実、作者主張、外部評価、推測、未確認情報を必ず分離してください。",
        height=90,
    )
    bundle_name = st.text_input("出力パッケージ名", value=f"url_prompt_package_{datetime.now().strftime('%Y%m%d_%H%M%S')}")

    if st.button("モデル別URLプロンプトを生成", type="primary"):
        urls = [line.strip() for line in urls_text.splitlines() if line.strip()]
        if not urls:
            st.warning("URLを1件以上入力してください。")
        elif not selected_models:
            st.warning("モデルを1件以上選択してください。")
        else:
            package = url_prompt_service.build_package(
                urls=urls,
                models=selected_models,
                objective=objective,
                depth=depth,
                audience=audience,
                evidence_mode=evidence_mode,
                enable_web_research=enable_web,
                include_mermaid=include_mermaid,
                include_plotly_plan=include_plotly,
                custom_instructions=custom_instruction,
                output_dir=Path("outputs/prompts") / bundle_name,
                bundle_name=bundle_name,
                make_zip=True,
            )
            st.session_state["url_prompt_package"] = package
            st.success(f"生成しました: {package.output_dir}")

    package = st.session_state.get("url_prompt_package")
    if package:
        st.markdown("### 生成結果")
        st.write(f"HTML: `{package.html_path}`")
        st.write(f"JSON: `{package.json_path}`")
        st.write(f"ZIP: `{package.zip_path}`")
        if package.zip_path and Path(package.zip_path).exists():
            st.download_button(
                "ZIPをダウンロード",
                Path(package.zip_path).read_bytes(),
                file_name=Path(package.zip_path).name,
                mime="application/zip",
            )
        for generated in package.prompts:
            with st.expander(f"{generated.model_label} / {generated.model_key}", expanded=False):
                st.text_area("プロンプト", generated.prompt, height=500, key=f"prompt_{generated.model_key}")
                st.download_button(
                    f"{generated.model_key}.md をダウンロード",
                    generated.prompt.encode("utf-8"),
                    file_name=f"{generated.model_key}.md",
                    mime="text/markdown",
                )

with tab_prompt:
    st.subheader("汎用プロンプト作成")
    profile_names = list(profiles.keys())
    profile = st.selectbox("プロファイル", profile_names, index=0 if profile_names else None)
    topic = st.text_area("テーマ", value="AI開発トレンドを調査して図解付きで説明する", height=120)
    for warning in validation_service.validate_topic(topic):
        st.warning(warning)
    if st.button("汎用プロンプトを生成"):
        result = prompt_service.build(topic=topic, profile_name=profile, output=Path("outputs/prompts/gui_generated_prompt.md"))
        st.session_state["generic_prompt"] = result.prompt
        st.success(f"保存しました: {result.output_path}")
    if st.session_state.get("generic_prompt"):
        st.text_area("生成プロンプト", st.session_state["generic_prompt"], height=420)

with tab_diagram:
    st.subheader("Mermaid図解作成")
    diagram_types = ui_options.get("diagram_types", ["flowchart", "sequence", "gantt", "mindmap"])
    diagram_type = st.selectbox("図解タイプ", diagram_types)
    diagram_topic = st.text_area("図解テーマ", value="URL入力からモデル別プロンプト生成まで", height=100)
    if st.button("Mermaid図を生成"):
        result = diagram_service.build(topic=diagram_topic, diagram_type=diagram_type, output=Path("outputs/diagrams/gui_generated_diagram.mmd"))
        st.session_state["mermaid"] = result.code
        st.success(f"保存しました: {result.output_path}")
    if st.session_state.get("mermaid"):
        st.code(st.session_state["mermaid"], language="mermaid")
        render_mermaid(st.session_state["mermaid"])

with tab_report:
    st.subheader("既存YAML帳票作成")
    input_path = st.text_input("入力YAML", value="examples/sample_research.yaml")
    report_name = st.text_input("出力HTML", value="outputs/reports/gui_report.html")
    profile_names = list(profiles.keys())
    profile_for_report = st.selectbox("帳票プロファイル", profile_names, index=0 if profile_names else None, key="profile_report")
    if st.button("HTML帳票を生成"):
        result = report_service.build(input_path=Path(input_path), profile_name=profile_for_report, output=Path(report_name))
        st.session_state["report_html"] = result.html
        st.success(f"保存しました: {result.output_path}")
    if st.session_state.get("report_html"):
        st.components.v1.html(st.session_state["report_html"], height=600, scrolling=True)

with tab_export:
    st.subheader("出力ディレクトリ")
    st.code("outputs/prompts/", language="text")
    st.code("outputs/reports/", language="text")
    st.code("outputs/diagrams/", language="text")
