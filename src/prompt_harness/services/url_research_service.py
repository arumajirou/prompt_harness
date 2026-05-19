from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from prompt_harness.project import find_project_root
from prompt_harness.url_research.beginner_explainer import BeginnerExplainer
from prompt_harness.url_research.diagram_builder import UrlResearchDiagramBuilder
from prompt_harness.url_research.fact_checker import FactCheckPolicy
from prompt_harness.url_research.github_analyzer import GithubAnalyzer
from prompt_harness.url_research.models import UrlFact, UrlResearchResult
from prompt_harness.url_research.prompt_strategy import PromptStrategyGuide
from prompt_harness.url_research.url_classifier import UrlClassifier
from prompt_harness.url_research.url_fetcher import UrlFetcher
from prompt_harness.url_research.url_report_builder import UrlReportBuilder


@dataclass(slots=True)
class UrlResearchRunResult:
    results: list[UrlResearchResult]
    html_path: Path | None = None
    markdown_path: Path | None = None
    json_path: Path | None = None
    html: str = ""


class UrlResearchService:
    """任意URLを分類・調査・ファクト分離・初心者向け解説化するサービス。"""

    def __init__(self, project_root: Path | None = None):
        self.project_root = find_project_root(project_root)
        self.classifier = UrlClassifier()
        self.github_analyzer = GithubAnalyzer()
        self.fetcher = UrlFetcher()
        self.policy = FactCheckPolicy()
        self.explainer = BeginnerExplainer()
        self.diagram_builder = UrlResearchDiagramBuilder()
        self.report_builder = UrlReportBuilder(self.project_root)
        self.prompt_strategy = PromptStrategyGuide(self.project_root)

    def research_urls(
        self,
        urls: list[str],
        live_fetch: bool = True,
        include_external_sources: bool = False,
        prompt_model: str = "openai_gpt_5_5_thinking",
    ) -> list[UrlResearchResult]:
        results = [self.research_one(url, live_fetch=live_fetch, prompt_model=prompt_model) for url in urls if url.strip()]
        # include_external_sources は将来のWeb検索拡張用。MVPでは一次情報とURL本文取得に限定する。
        _ = include_external_sources
        return results

    def research_one(self, url: str, live_fetch: bool = True, prompt_model: str = "openai_gpt_5_5_thinking") -> UrlResearchResult:
        classification = self.classifier.classify(url)
        risks = self.policy.generic_risks(classification)
        verified: list[UrlFact] = [UrlFact("URL", url, url, "high"), UrlFact("分類", classification.source_type, url, "high")]
        author_claims: list[UrlFact] = []
        uncertain_claims: list[UrlFact] = []
        install_commands: list[str] = []
        use_cases: list[str] = []
        references: list[str] = [url]
        metadata: dict = {"host": classification.host, "path_parts": classification.path_parts}
        title = url
        description = ""
        freshness = 0.45

        if classification.source_type == "github_repository":
            repo_data = self.github_analyzer.analyze(classification, live_fetch=live_fetch)
            title = repo_data.title
            description = repo_data.description
            verified.extend(repo_data.facts)
            author_claims.extend(repo_data.claims)
            risks.extend(repo_data.risks)
            install_commands.extend(repo_data.install_commands)
            use_cases.extend(repo_data.use_cases)
            references.extend(repo_data.references)
            metadata.update(repo_data.metadata)
            if repo_data.description:
                metadata["description"] = repo_data.description
            if repo_data.readme:
                metadata["readme_excerpt"] = repo_data.readme[:8000]
            freshness = getattr(repo_data, "freshness_score", 0.45) or repo_data.metadata.get("freshness_score", 0.45) or 0.45
        else:
            if live_fetch:
                fetched = self.fetcher.fetch(url)
                title = fetched.title or url
                description = fetched.text[:280]
                metadata.update({"status_code": fetched.status_code, "final_url": fetched.final_url})
                if fetched.error:
                    risks.append(f"URL本文取得に失敗しました: {fetched.error}")
                else:
                    verified.append(UrlFact("ページタイトル", title, fetched.final_url, "medium"))
                    if fetched.status_code:
                        verified.append(UrlFact("HTTPステータス", str(fetched.status_code), fetched.final_url, "medium"))
            else:
                title = classification.host or url
                risks.append("オフライン解析のため、本文・更新状況・外部評価は未取得です。")

        if not use_cases:
            use_cases = self._default_use_cases(classification.source_type)
        readme_excerpt = str(metadata.get("readme_excerpt", ""))
        summary = self.explainer.build_short_summary(title, classification.source_type, description, readme_excerpt)
        trust = self.policy.trust_score(classification, verified, risks)
        result = UrlResearchResult(
            url=url,
            title=title,
            source_type=classification.source_type,
            summary_short=summary,
            beginner_explanation="",
            technical_explanation="",
            verified_facts=verified,
            author_claims=author_claims,
            uncertain_claims=uncertain_claims,
            risks=risks,
            use_cases=use_cases,
            install_commands=install_commands,
            trust_score=trust,
            freshness_score=float(freshness),
            references=sorted(set(references)),
            raw_metadata=metadata,
            prompt_strategy_notes=self.prompt_strategy.notes_for(prompt_model),
        )
        result = self.explainer.enrich_result(result)
        result.diagram_mermaid = self.diagram_builder.build(result)
        return result

    def build_report(
        self,
        urls: list[str],
        output_html: Path = Path("outputs/reports/url_research_report.html"),
        output_markdown: Path | None = Path("outputs/prompts/url_research_report.md"),
        output_json: Path | None = Path("outputs/reports/url_research_report.json"),
        live_fetch: bool = True,
        prompt_model: str = "openai_gpt_5_5_thinking",
    ) -> UrlResearchRunResult:
        results = self.research_urls(urls, live_fetch=live_fetch, prompt_model=prompt_model)
        html_path = self._resolve(output_html)
        self.report_builder.save_html(results, html_path)
        markdown_path = None
        json_path = None
        if output_markdown is not None:
            markdown_path = self._resolve(output_markdown)
            self.report_builder.save_markdown(results, markdown_path)
        if output_json is not None:
            json_path = self._resolve(output_json)
            self.report_builder.save_json(results, json_path)
        return UrlResearchRunResult(
            results=results,
            html_path=html_path,
            markdown_path=markdown_path,
            json_path=json_path,
            html=html_path.read_text(encoding="utf-8"),
        )

    def _resolve(self, path: Path) -> Path:
        return path if path.is_absolute() else self.project_root / path

    def _default_use_cases(self, source_type: str) -> list[str]:
        mapping = {
            "github_repository": ["導入候補ツールの調査", "READMEと更新状況の確認", "技術選定の比較材料"],
            "official_docs": ["仕様確認", "実装方針の根拠確認", "ベストプラクティスの抽出"],
            "arxiv_paper": ["研究動向の把握", "手法比較", "先行研究の整理"],
            "community_discussion": ["現場の反応確認", "課題や不満の抽出", "仮説生成"],
        }
        return mapping.get(source_type, ["概要把握", "導入判断", "リスク確認"])
