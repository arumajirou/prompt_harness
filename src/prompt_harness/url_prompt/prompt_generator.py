from __future__ import annotations

import textwrap
from pathlib import Path

from prompt_harness.url_prompt.model_prompt_rules import ModelPromptRule, ModelPromptRuleBook
from prompt_harness.url_prompt.models import GeneratedUrlPrompt, UrlPromptRequest, UrlTarget
from prompt_harness.url_prompt.url_target_builder import UrlTargetBuilder


class UrlPromptGenerator:
    """指定URLを各LLMへ渡すためのモデル別プロンプトを生成する。"""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.rulebook = ModelPromptRuleBook(project_root)
        self.target_builder = UrlTargetBuilder()

    def build_targets(self, urls: list[str]) -> list[UrlTarget]:
        return self.target_builder.build_many(urls)

    def generate(self, request: UrlPromptRequest) -> list[GeneratedUrlPrompt]:
        targets = self.build_targets(request.urls)
        if not request.models:
            request.models = ["openai_gpt_5_5_thinking"]
        return [self._generate_one(request, targets, self.rulebook.get(model_key)) for model_key in request.models]

    def _generate_one(self, request: UrlPromptRequest, targets: list[UrlTarget], rule: ModelPromptRule) -> GeneratedUrlPrompt:
        common = self.rulebook.common()
        common_contract = [str(x) for x in common.get("prompt_output_contract", [])]
        fact_rules = [str(x) for x in common.get("fact_check_rules", [])]
        report_sections = [str(x) for x in common.get("target_answer_sections", [])]
        url_block = self._format_urls(targets)
        output_contract = self._format_list(common_contract)
        fact_rule_block = self._format_list(fact_rules)
        section_block = self._format_list(report_sections)
        model_rule_block = self._format_list(rule.prompt_rules)
        custom = request.custom_instructions.strip() or "なし"
        web_policy = "必要に応じて最新情報を検索し、取得日・出典・不確実性を明記する。" if request.enable_web_research else "外部検索は行わず、入力URLと与えられた情報だけを使う。"
        diagram_policy = "Mermaidコードを必ず1つ以上作成する。" if request.include_mermaid else "図解コードは不要。"
        plotly_policy = "必要ならPlotlyで作るべきグラフ案とデータスキーマも提案する。" if request.include_plotly_plan else "Plotly案は不要。"
        json_policy = "最後に machine_readable_summary のJSONを出す。" if request.include_output_json else "JSON出力は不要。"

        core_task = f"""
あなたは、指定URLを調査して、別の利用者が意思決定できる品質の解説を作る調査・解説エージェントです。

目的:
{request.objective}

対象URL:
{url_block}

調査深度: {request.depth}
対象読者: {request.audience}
出力言語: {request.language}
証拠厳格度: {request.evidence_mode}
Web調査方針: {web_policy}
図解方針: {diagram_policy}
可視化方針: {plotly_policy}
JSON方針: {json_policy}
追加指示: {custom}

必須のファクトチェック規則:
{fact_rule_block}

最終回答に必ず含める章:
{section_block}

出力品質契約:
{output_contract}
""".strip()

        model_specific = f"""
モデル別の書き方:
モデル: {rule.label}
系統: {rule.family}
得意領域: {', '.join(rule.best_for) if rule.best_for else '未指定'}
推論方針: {rule.reasoning_policy}
キャッシュ/長文方針: {rule.cache_policy or '特になし'}

このモデルで守る指示:
{model_rule_block}
""".strip()

        prompt = self._wrap_by_model(rule, core_task, model_specific)
        system_prompt, developer_prompt, user_prompt = self._split_messages(rule, core_task, model_specific)
        return GeneratedUrlPrompt(
            model_key=rule.key,
            model_label=rule.label,
            family=rule.family,
            prompt=prompt,
            system_prompt=system_prompt,
            developer_prompt=developer_prompt,
            user_prompt=user_prompt,
            notes=rule.prompt_rules[:],
        )

    def _format_urls(self, targets: list[UrlTarget]) -> str:
        lines = []
        for index, target in enumerate(targets, start=1):
            bits = [f"{index}. {target.url}", f"種別候補={target.source_type}"]
            if target.label:
                bits.append(f"ラベル={target.label}")
            if target.owner and target.repo:
                bits.append(f"GitHub={target.owner}/{target.repo}")
            lines.append(" / ".join(bits))
        return "\n".join(lines) if lines else "未指定"

    def _format_list(self, items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items) if items else "- 指定なし"

    def _wrap_by_model(self, rule: ModelPromptRule, core_task: str, model_specific: str) -> str:
        if rule.key == "claude":
            return textwrap.dedent(
                f"""
                <role>
                あなたは、URL調査・ファクトチェック・初心者向け解説に強いリードリサーチャーです。
                </role>

                <model_guidance>
                {model_specific}
                </model_guidance>

                <task>
                {core_task}
                </task>

                <important>
                事実、作者主張、推測、未確認情報を混ぜないでください。最終回答だけを出してください。
                </important>
                """
            ).strip()
        if rule.key == "qwen":
            return textwrap.dedent(
                f"""
                /think
                # Role
                あなたは、URL調査・ファクトチェック・図解説明の専門家です。

                # Model Guidance
                {model_specific}

                # Task
                {core_task}

                # Final Output Rule
                内部推論は出さず、検証済みの最終回答だけを日本語で出してください。
                """
            ).strip()
        if rule.key == "gemini":
            return textwrap.dedent(
                f"""
                # 目的
                指定URLについて、信頼できる根拠に基づく調査・解説を作成してください。

                # モデル別方針
                {model_specific}

                # 入力と制約
                {core_task}

                # 最後に実行すること
                URLごとに、初心者が直感的に理解できる説明、ファクトチェック表、導入判断、Mermaid図解を出してください。
                """
            ).strip()
        if rule.key == "grok":
            return textwrap.dedent(
                f"""
                # Stable System Context
                あなたは、リアルタイム情報と一次情報の区別を重視する調査エージェントです。
                事実・意見・推測を分離し、取得日時が重要な情報は明記してください。

                # Static Model Guidance
                {model_specific}

                # User Task
                {core_task}

                # Response Rule
                断定しすぎず、根拠と不確実性を明確にして最終回答を出してください。
                """
            ).strip()
        return textwrap.dedent(
            f"""
            # Role
            あなたは、URL調査・ファクトチェック・初心者向け図解説明に強いリードリサーチャーです。

            # Model Guidance
            {model_specific}

            # Task
            {core_task}

            # Final Answer Rule
            内部推論は表示しないでください。根拠、判断、不確実性、次の検証手順がわかる最終回答だけを出してください。
            """
        ).strip()

    def _split_messages(self, rule: ModelPromptRule, core_task: str, model_specific: str) -> tuple[str, str, str]:
        system = "URL調査・ファクトチェック・初心者向け説明を行う専門エージェントとして振る舞う。"
        developer = model_specific
        user = core_task
        if rule.key == "claude":
            system = "You are a careful research and explanation agent. Use XML-structured instructions and keep facts separated from claims."
        elif rule.key.startswith("openai"):
            system = "You are a concise, outcome-first research agent. Separate verified facts, claims, and uncertainty."
        elif rule.key == "gemini":
            system = "Be precise, direct, and consistent. Use the provided URLs and cite evidence clearly."
        elif rule.key == "grok":
            system = "Prioritize timely evidence, skepticism, and clear separation of fact, opinion, and inference."
        elif rule.key == "qwen":
            system = "/think\nYou are a multilingual research agent. Decompose complex URL research and return only the final answer."
        return system, developer, user
