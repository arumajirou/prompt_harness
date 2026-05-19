from __future__ import annotations

from pathlib import Path

from prompt_harness.composer.config_loader import ConfigLoader
from prompt_harness.models import PromptProfile, SourceRecord


class PromptBuilder:
    """プロンプト部品と設定ファイルを合成する。"""

    BASE_ORDER = [
        "base/role.md",
        "base/task.md",
        "base/context.md",
        "base/constraints.md",
        "base/output_format.md",
    ]

    PACK_BY_DEPTH = {
        "basic": ["packs/beginner_explanation_prompt.md", "packs/diagram_prompt.md"],
        "deep": ["packs/research_prompt.md", "packs/deep_explanation_prompt.md", "packs/diagram_prompt.md"],
        "step_by_step": ["packs/mermaid_prompt.md", "packs/diagram_prompt.md"],
        "comparative": ["packs/research_prompt.md", "packs/plotly_prompt.md"],
    }

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.loader = ConfigLoader(project_root)

    def load_profile(self, name: str) -> PromptProfile:
        data = self.loader.load_yaml("configs/prompt_profiles.yaml")
        profiles = data.get("profiles", {})
        if name not in profiles:
            available = ", ".join(sorted(profiles))
            raise KeyError(f"profile '{name}' が見つかりません。利用可能: {available}")
        return PromptProfile.from_dict(name, profiles[name])

    def build(self, topic: str, profile_name: str, records: list[SourceRecord] | None = None) -> str:
        profile = self.load_profile(profile_name)
        parts = self.loader.load_prompt_parts()

        selected_parts: list[str] = []
        for key in self.BASE_ORDER:
            selected_parts.append(parts[key])

        for key in self.PACK_BY_DEPTH.get(profile.explanation_depth, []):
            if key in parts:
                selected_parts.append(parts[key])

        source_block = self._render_source_block(records or [])
        profile_block = self._render_profile_block(profile)

        return "\n\n".join(
            [
                "# 生成プロンプト",
                f"## テーマ\n{topic}",
                profile_block,
                *selected_parts,
                source_block,
                self._render_validation_block(profile),
            ]
        ).strip() + "\n"

    def _render_profile_block(self, profile: PromptProfile) -> str:
        diagrams = ", ".join(profile.diagrams) if profile.diagrams else "なし"
        return f"""## 使用プロファイル

- 名前: {profile.label}
- 説明深度: {profile.explanation_depth}
- トーン: {profile.tone}
- 調査モード: {profile.research_mode}
- 図解: {diagrams}
- 出力スタイル: {profile.output_style}
- 検証レベル: {profile.validation_level}
""".strip()

    def _render_source_block(self, records: list[SourceRecord]) -> str:
        if not records:
            return "## 参照ソース\n必要に応じて、公式情報・論文・実装・コミュニティ情報を調査してください。"

        lines = ["## 参照ソース"]
        for record in records:
            lines.append(
                f"- {record.title}: {record.summary} "
                f"(type={record.source_type}, trust={record.trust_score:.3f}, url={record.url})"
            )
        return "\n".join(lines)

    def _render_validation_block(self, profile: PromptProfile) -> str:
        if profile.validation_level == "strict":
            return """## 検証条件

- 公式情報、論文、実装、コミュニティ情報を分けて評価する。
- 変更されやすい事実は最新確認する。
- Mermaidコードは構文エラーになりやすい記号を避ける。
- 出力形式、前提、限界、次のアクションを明記する。
- 信頼度の低い情報は断定しない。
""".strip()
        return """## 検証条件

- 出力形式を守る。
- 情報源の種類を明記する。
- 不確かな情報は不確かと書く。
""".strip()
