from __future__ import annotations


class PromptValidator:
    """生成プロンプトに必須セクションが含まれるか確認する。"""

    REQUIRED_KEYWORDS = ["テーマ", "使用プロファイル", "制約", "出力形式", "検証条件"]

    def validate(self, prompt: str) -> list[str]:
        errors: list[str] = []
        for keyword in self.REQUIRED_KEYWORDS:
            if keyword not in prompt:
                errors.append(f"必須項目が不足しています: {keyword}")
        return errors
