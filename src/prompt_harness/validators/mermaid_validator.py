from __future__ import annotations


class MermaidValidator:
    """軽量なMermaid構文チェック。外部CLIまでは呼び出さない。"""

    SUPPORTED_PREFIXES = (
        "flowchart",
        "graph",
        "sequenceDiagram",
        "gantt",
        "mindmap",
        "classDiagram",
        "erDiagram",
    )

    def validate(self, code: str) -> list[str]:
        errors: list[str] = []
        stripped = code.strip()
        if not stripped:
            return ["Mermaidコードが空です。"]
        if not stripped.startswith(self.SUPPORTED_PREFIXES):
            errors.append("サポート対象のMermaid図タイプで始まっていません。")
        if "```" in stripped:
            errors.append("コードフェンスは含めず、Mermaid本文のみを渡してください。")
        return errors
