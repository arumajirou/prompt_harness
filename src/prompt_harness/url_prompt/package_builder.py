from __future__ import annotations

import json
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from prompt_harness.url_prompt.models import UrlPromptPackage, UrlPromptRequest
from prompt_harness.url_prompt.prompt_generator import UrlPromptGenerator


class UrlPromptPackageBuilder:
    """モデル別URL調査プロンプトをMarkdown/JSON/HTML/ZIPへ保存する。"""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.generator = UrlPromptGenerator(project_root)
        self.env = Environment(
            loader=FileSystemLoader(str(project_root / "templates")),
            autoescape=select_autoescape(["html", "xml"]),
        )

    def build(
        self,
        request: UrlPromptRequest,
        output_dir: Path = Path("outputs/prompts/url_prompt_package"),
        bundle_name: str = "url_prompt_package",
        make_zip: bool = True,
    ) -> UrlPromptPackage:
        resolved_dir = output_dir if output_dir.is_absolute() else self.project_root / output_dir
        resolved_dir.mkdir(parents=True, exist_ok=True)
        prompts = self.generator.generate(request)
        targets = self.generator.build_targets(request.urls)
        for generated in prompts:
            path = resolved_dir / f"{generated.model_key}.md"
            path.write_text(generated.prompt, encoding="utf-8")
            generated.output_path = path
        package = UrlPromptPackage(request=request, targets=targets, prompts=prompts, output_dir=resolved_dir)
        json_path = resolved_dir / f"{bundle_name}.json"
        json_path.write_text(json.dumps(package.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        html_path = resolved_dir / f"{bundle_name}.html"
        html = self._render_html(package)
        html_path.write_text(html, encoding="utf-8")
        package.json_path = json_path
        package.html_path = html_path
        if make_zip:
            zip_base = resolved_dir.parent / bundle_name
            zip_path = Path(shutil.make_archive(str(zip_base), "zip", root_dir=resolved_dir))
            package.zip_path = zip_path
        return package

    def _render_html(self, package: UrlPromptPackage) -> str:
        template = self.env.get_template("url_prompt_package.html.j2")
        return template.render(package=package)
