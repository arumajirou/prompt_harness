from __future__ import annotations

from app.state import session_keys as keys


def initialize_session_state(st, default_profile: str = "deep_research") -> None:
    defaults = {
        keys.TOPIC: "Hugging Face PapersとGitHub TrendingからAI開発トレンドを調査して図解する",
        keys.SELECTED_PROFILE: default_profile,
        keys.SELECTED_SOURCES: ["huggingface_papers", "github_trending", "arxiv"],
        keys.DIAGRAM_TYPE: "flowchart",
        keys.GENERATED_PROMPT: "",
        keys.GENERATED_MERMAID: "",
        keys.GENERATED_REPORT_PATH: "",
        keys.GENERATED_REPORT_HTML: "",
        keys.WARNINGS: [],
        keys.URL_INPUTS: "https://github.com/soxoj/maigret\nhttps://github.com/tirth8205/code-review-graph",
        keys.GENERATED_URL_REPORT_HTML: "",
        keys.GENERATED_URL_REPORT_PATH: "",
        keys.GENERATED_URL_REPORT_MD: "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
