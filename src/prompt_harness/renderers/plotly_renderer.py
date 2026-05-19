from __future__ import annotations

from prompt_harness.models import SourceRecord


class PlotlyRenderer:
    """PlotlyグラフをHTMLフラグメントとして生成する。"""

    def source_score_bar(self, records: list[SourceRecord]) -> str:
        if not records:
            return "<p>グラフ用データがありません。</p>"

        try:
            import plotly.express as px
        except Exception:
            rows = "".join(
                f"<tr><td>{r.title}</td><td>{r.trust_score:.3f}</td></tr>" for r in records
            )
            return f"<table><tr><th>Source</th><th>Trust</th></tr>{rows}</table>"

        data = [
            {
                "title": record.title,
                "source_type": record.source_type,
                "trust_score": record.trust_score,
                "trend": record.metrics.get("trend", 0.0),
                "relevance": record.metrics.get("relevance", 0.0),
            }
            for record in records
        ]
        fig = px.bar(
            data,
            x="title",
            y="trust_score",
            hover_data=["source_type", "trend", "relevance"],
            title="情報源別 信頼度スコア",
        )
        fig.update_layout(xaxis_title="情報源", yaxis_title="信頼度", xaxis_tickangle=-25)
        return fig.to_html(full_html=False, include_plotlyjs="cdn")

    def source_scatter(self, records: list[SourceRecord]) -> str:
        if not records:
            return "<p>散布図用データがありません。</p>"

        try:
            import plotly.express as px
        except Exception:
            return "<p>Plotlyが利用できないため散布図を生成できません。</p>"

        data = [
            {
                "title": record.title,
                "source_type": record.source_type,
                "trust_score": record.trust_score,
                "trend": record.metrics.get("trend", 0.0),
                "relevance": record.metrics.get("relevance", 0.0),
            }
            for record in records
        ]
        fig = px.scatter(
            data,
            x="trust_score",
            y="trend",
            size="relevance",
            hover_name="title",
            hover_data=["source_type"],
            title="信頼度 × トレンド性",
        )
        fig.update_layout(xaxis_title="信頼度", yaxis_title="トレンド性")
        return fig.to_html(full_html=False, include_plotlyjs=False)
