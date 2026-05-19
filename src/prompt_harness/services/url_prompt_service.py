from __future__ import annotations

from pathlib import Path

from prompt_harness.project import find_project_root
from prompt_harness.url_prompt.model_prompt_rules import ModelPromptRuleBook
from prompt_harness.url_prompt.models import UrlPromptPackage, UrlPromptRequest
from prompt_harness.url_prompt.package_builder import UrlPromptPackageBuilder


class UrlPromptService:
    """指定URLを各LLMへ渡すためのプロンプトパッケージを生成するサービス。"""

    def __init__(self, project_root: Path | None = None):
        self.project_root = find_project_root(project_root)
        self.rulebook = ModelPromptRuleBook(self.project_root)
        self.builder = UrlPromptPackageBuilder(self.project_root)

    def model_options(self) -> list[str]:
        return self.rulebook.model_keys()

    def build_package(
        self,
        urls: list[str],
        models: list[str] | None = None,
        objective: str = "指定URLを網羅的・体系的・段階的・探索的・横断的に調査し、初心者にも直感的に理解できる解説を作る。",
        depth: str = "deep",
        audience: str = "beginner",
        language: str = "ja",
        evidence_mode: str = "strict",
        enable_web_research: bool = True,
        include_mermaid: bool = True,
        include_plotly_plan: bool = True,
        include_fact_check_matrix: bool = True,
        include_output_json: bool = True,
        custom_instructions: str = "",
        output_dir: Path = Path("outputs/prompts/url_prompt_package"),
        bundle_name: str = "url_prompt_package",
        make_zip: bool = True,
    ) -> UrlPromptPackage:
        selected_models = models or ["openai_gpt_5_5_thinking"]
        request = UrlPromptRequest(
            urls=urls,
            models=selected_models,
            objective=objective,
            depth=depth,  # type: ignore[arg-type]
            audience=audience,  # type: ignore[arg-type]
            language=language,
            evidence_mode=evidence_mode,  # type: ignore[arg-type]
            enable_web_research=enable_web_research,
            include_mermaid=include_mermaid,
            include_plotly_plan=include_plotly_plan,
            include_fact_check_matrix=include_fact_check_matrix,
            include_output_json=include_output_json,
            custom_instructions=custom_instructions,
        )
        return self.builder.build(request, output_dir=output_dir, bundle_name=bundle_name, make_zip=make_zip)
