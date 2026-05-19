from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
import yaml
from rich.console import Console

from prompt_harness.composer.prompt_builder import PromptBuilder
from prompt_harness.models import SourceRecord
from prompt_harness.renderers.html_renderer import HtmlRenderer
from prompt_harness.renderers.mermaid_renderer import MermaidRenderer
from prompt_harness.scoring.trust_score import TrustScorer
from prompt_harness.composer.config_loader import ConfigLoader
from prompt_harness.validators.mermaid_validator import MermaidValidator
from prompt_harness.validators.prompt_validator import PromptValidator
from prompt_harness.services.url_research_service import UrlResearchService
from prompt_harness.services.url_prompt_service import UrlPromptService

app = typer.Typer(help="Research-driven prompt harness CLI")
console = Console()


def find_project_root(start: Optional[Path] = None) -> Path:
    current = (start or Path.cwd()).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "pyproject.toml").exists() and (candidate / "configs").exists():
            return candidate
    return current


def load_records(input_path: Path) -> tuple[str, str, list[SourceRecord]]:
    data = yaml.safe_load(input_path.read_text(encoding="utf-8")) or {}
    topic = str(data.get("topic", "Untitled"))
    summary = str(data.get("summary", ""))
    records = [SourceRecord.from_dict(item) for item in data.get("records", [])]
    return topic, summary, records


def score_records(project_root: Path, records: list[SourceRecord]) -> list[SourceRecord]:
    policy = ConfigLoader(project_root).load_yaml("configs/trust_policy.yaml")
    return TrustScorer(policy).apply(records)


@app.command()
def build_prompt(
    topic: str = typer.Option(..., "--topic", "-t", help="プロンプトのテーマ"),
    profile: str = typer.Option("beginner_short", "--profile", "-p", help="プロファイル名"),
    output: Path = typer.Option(Path("outputs/prompts/generated_prompt.md"), "--output", "-o"),
) -> None:
    """テーマとプロファイルからプロンプトを生成する。"""
    project_root = find_project_root()
    builder = PromptBuilder(project_root)
    prompt = builder.build(topic=topic, profile_name=profile)
    errors = PromptValidator().validate(prompt)
    if errors:
        for error in errors:
            console.print(f"[yellow]警告:[/yellow] {error}")
    output = project_root / output if not output.is_absolute() else output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(prompt, encoding="utf-8")
    console.print(f"[green]生成しました:[/green] {output}")


@app.command()
def diagram(
    diagram_type: str = typer.Option("flowchart", "--diagram-type", "-d"),
    topic: str = typer.Option(..., "--topic", "-t"),
    output: Path = typer.Option(Path("outputs/diagrams/generated.mmd"), "--output", "-o"),
) -> None:
    """Mermaid図を生成する。"""
    project_root = find_project_root()
    renderer = MermaidRenderer()
    code = renderer.render(diagram_type, topic)
    errors = MermaidValidator().validate(code)
    if errors:
        for error in errors:
            console.print(f"[yellow]警告:[/yellow] {error}")
    output = project_root / output if not output.is_absolute() else output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(code, encoding="utf-8")
    console.print(f"[green]生成しました:[/green] {output}")


@app.command()
def report(
    input: Path = typer.Option(Path("examples/sample_research.yaml"), "--input", "-i"),
    profile: str = typer.Option("deep_research", "--profile", "-p"),
    output: Path = typer.Option(Path("outputs/reports/report.html"), "--output", "-o"),
) -> None:
    """YAML入力からHTML帳票を生成する。"""
    project_root = find_project_root()
    input_path = project_root / input if not input.is_absolute() else input
    topic, summary, records = load_records(input_path)
    records = score_records(project_root, records)

    builder = PromptBuilder(project_root)
    generated_prompt = builder.build(topic=topic, profile_name=profile, records=records)
    profile_obj = builder.load_profile(profile)

    output_path = project_root / output if not output.is_absolute() else output
    HtmlRenderer(project_root).save_report(
        topic=topic,
        summary=summary,
        profile=profile_obj,
        records=records,
        generated_prompt=generated_prompt,
        output=output_path,
    )
    console.print(f"[green]HTML帳票を生成しました:[/green] {output_path}")


@app.command("url-research")
def url_research(
    urls: list[str] = typer.Argument(..., help="調査対象URL。複数指定できます。"),
    output_html: Path = typer.Option(Path("outputs/reports/url_research_report.html"), "--output-html", help="HTML出力先"),
    output_markdown: Path = typer.Option(Path("outputs/prompts/url_research_report.md"), "--output-md", help="Markdown出力先"),
    output_json: Path = typer.Option(Path("outputs/reports/url_research_report.json"), "--output-json", help="JSON出力先"),
    offline: bool = typer.Option(False, "--offline", help="ネットワーク取得を行わずURL分類だけで生成する"),
    prompt_model: str = typer.Option(
        "openai_gpt_5_5_thinking",
        "--prompt-model",
        help="レポート生成時に参照するモデル別プロンプト方針",
    ),
) -> None:
    """任意URLを調査し、初心者向けHTML帳票を生成する。"""
    project_root = find_project_root()
    service = UrlResearchService(project_root)
    result = service.build_report(
        urls=urls,
        output_html=output_html,
        output_markdown=output_markdown,
        output_json=output_json,
        live_fetch=not offline,
        prompt_model=prompt_model,
    )
    console.print(f"[green]URL調査HTMLを生成しました:[/green] {result.html_path}")
    if result.markdown_path:
        console.print(f"[green]Markdownを生成しました:[/green] {result.markdown_path}")
    if result.json_path:
        console.print(f"[green]JSONを生成しました:[/green] {result.json_path}")
    for item in result.results:
        console.print(f"- {item.title}: trust={item.trust_score:.3f}, freshness={item.freshness_score:.3f}, type={item.source_type}")


@app.command("url-prompt")
def url_prompt(
    urls: list[str] = typer.Argument(..., help="プロンプトへ埋め込む対象URL。複数指定できます。"),
    models: list[str] = typer.Option(
        ["openai_gpt_5_5_thinking"],
        "--model",
        "-m",
        help="生成対象モデル。複数指定できます。例: -m claude -m gemini",
    ),
    objective: str = typer.Option(
        "指定URLを網羅的・体系的・段階的・探索的・横断的に調査し、初心者にも直感的に理解できる解説を作る。",
        "--objective",
        help="LLMに実行させる目的",
    ),
    depth: str = typer.Option("deep", "--depth", help="quick / standard / deep / comprehensive"),
    audience: str = typer.Option("beginner", "--audience", help="beginner / engineer / manager / researcher / mixed"),
    evidence_mode: str = typer.Option("strict", "--evidence-mode", help="strict / balanced / exploratory"),
    no_web: bool = typer.Option(False, "--no-web", help="生成プロンプト内でWeb調査を禁止する"),
    no_mermaid: bool = typer.Option(False, "--no-mermaid", help="生成プロンプト内でMermaid図解を要求しない"),
    no_plotly: bool = typer.Option(False, "--no-plotly", help="生成プロンプト内でPlotly案を要求しない"),
    custom_instruction: str = typer.Option("", "--custom", help="追加指示"),
    output_dir: Path = typer.Option(Path("outputs/prompts/url_prompt_package"), "--output-dir", help="出力ディレクトリ"),
    bundle_name: str = typer.Option("url_prompt_package", "--bundle-name", help="HTML/JSON/ZIPのベース名"),
) -> None:
    """指定URLを各LLMに渡すためのモデル別プロンプトパッケージを生成する。"""
    project_root = find_project_root()
    service = UrlPromptService(project_root)
    package = service.build_package(
        urls=urls,
        models=models,
        objective=objective,
        depth=depth,
        audience=audience,
        evidence_mode=evidence_mode,
        enable_web_research=not no_web,
        include_mermaid=not no_mermaid,
        include_plotly_plan=not no_plotly,
        custom_instructions=custom_instruction,
        output_dir=output_dir,
        bundle_name=bundle_name,
        make_zip=True,
    )
    console.print(f"[green]URLプロンプトパッケージを生成しました:[/green] {package.output_dir}")
    if package.html_path:
        console.print(f"[green]HTML:[/green] {package.html_path}")
    if package.json_path:
        console.print(f"[green]JSON:[/green] {package.json_path}")
    if package.zip_path:
        console.print(f"[green]ZIP:[/green] {package.zip_path}")
    for prompt in package.prompts:
        console.print(f"- {prompt.model_label}: {prompt.output_path}")


@app.command()
def inspect_config() -> None:
    """利用可能なプロファイルとソースを表示する。"""
    project_root = find_project_root()
    loader = ConfigLoader(project_root)
    profiles = loader.load_yaml("configs/prompt_profiles.yaml").get("profiles", {})
    sources = loader.load_yaml("configs/sources.yaml").get("sources", [])
    console.print("[bold]Profiles[/bold]")
    for name, profile in profiles.items():
        console.print(f"- {name}: {profile.get('label', name)}")
    console.print("\n[bold]Sources[/bold]")
    for source in sources:
        console.print(f"- {source.get('id')}: {source.get('url')}")


if __name__ == "__main__":
    app()
