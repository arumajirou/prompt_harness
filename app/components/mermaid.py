from __future__ import annotations

import html

import streamlit.components.v1 as components


def render_mermaid(code: str, height: int = 420) -> None:
    escaped = html.escape(code)
    components.html(
        f"""
        <div class="mermaid">{escaped}</div>
        <script type="module">
          import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
          mermaid.initialize({{ startOnLoad: true, theme: 'default' }});
        </script>
        """,
        height=height,
        scrolling=True,
    )
