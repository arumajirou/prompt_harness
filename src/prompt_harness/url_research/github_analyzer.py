from __future__ import annotations

import base64
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import requests

from prompt_harness.url_research.models import UrlFact
from prompt_harness.url_research.url_classifier import UrlClassification


@dataclass(slots=True)
class GithubRepositoryData:
    title: str
    description: str
    readme: str
    facts: list[UrlFact] = field(default_factory=list)
    claims: list[UrlFact] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    install_commands: list[str] = field(default_factory=list)
    use_cases: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    references: list[str] = field(default_factory=list)
    freshness_score: float = 0.45


class GithubAnalyzer:
    """GitHub APIとREADMEからリポジトリの基礎情報を読む。"""

    API_URL = "https://api.github.com/repos/{owner}/{repo}"

    def __init__(self, timeout: int = 20):
        self.timeout = timeout
        self.headers = {
            "User-Agent": "prompt-harness-url-research/0.3 (+local research tool)",
            "Accept": "application/vnd.github+json",
        }

    def analyze(self, classification: UrlClassification, live_fetch: bool = True) -> GithubRepositoryData:
        owner = classification.owner or "unknown"
        repo = classification.repo or "unknown"
        data = GithubRepositoryData(
            title=f"{owner}/{repo}",
            description="GitHubリポジトリです。",
            readme="",
            references=[classification.url],
            metadata={"owner": owner, "repo": repo},
        )
        data.facts.append(UrlFact("URL分類", "GitHubリポジトリ", classification.url, "high"))
        data.facts.append(UrlFact("所有者", owner, classification.url, "high"))
        data.facts.append(UrlFact("リポジトリ名", repo, classification.url, "high"))

        if not live_fetch:
            data.risks.append("オフライン解析のため、スター数・更新日・README内容は未取得です。")
            return data

        repo_api = self.API_URL.format(owner=owner, repo=repo)
        try:
            response = requests.get(repo_api, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            repo_json = response.json()
            data.description = repo_json.get("description") or data.description
            data.metadata.update(repo_json)
            data.references.append(repo_api)
            data.facts.extend(
                [
                    UrlFact("説明", data.description, repo_api, "high"),
                    UrlFact("主な言語", str(repo_json.get("language") or "未指定"), repo_api, "high"),
                    UrlFact("スター数", str(repo_json.get("stargazers_count", "未取得")), repo_api, "high"),
                    UrlFact("Fork数", str(repo_json.get("forks_count", "未取得")), repo_api, "high"),
                    UrlFact("ライセンス", self._license_name(repo_json), repo_api, "high"),
                    UrlFact("最終更新", str(repo_json.get("updated_at") or "未取得"), repo_api, "high"),
                ]
            )
            if repo_json.get("archived"):
                data.risks.append("リポジトリが archived（読み取り専用）です。導入前に代替やForkを確認してください。")
            if not repo_json.get("license"):
                data.risks.append("GitHub API上でライセンスが確認できません。商用利用や再配布前にLICENSEファイルを確認してください。")
            data.facts.append(
                UrlFact("オープンIssue数", str(repo_json.get("open_issues_count", "未取得")), repo_api, "medium")
            )
            data.freshness_score = self._freshness_score(repo_json.get("pushed_at") or repo_json.get("updated_at"))
        except Exception as exc:  # noqa: BLE001
            data.risks.append(f"GitHub API取得に失敗しました: {exc}")

        readme_api = f"{repo_api}/readme"
        try:
            response = requests.get(readme_api, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            readme_json = response.json()
            encoded = readme_json.get("content", "")
            if encoded:
                data.readme = base64.b64decode(encoded).decode("utf-8", errors="replace")
                data.references.append(readme_api)
                data.facts.append(UrlFact("README", "READMEをGitHub APIから取得しました。", readme_api, "high"))
                self._extract_readme_signals(data)
        except Exception as exc:  # noqa: BLE001
            data.risks.append(f"README取得に失敗しました: {exc}")
        return data

    def _extract_readme_signals(self, data: GithubRepositoryData) -> None:
        readme_lower = data.readme.lower()
        lines = data.readme.splitlines()
        seen_claims: set[str] = set()
        for line in lines:
            stripped = line.strip()
            lowered = stripped.lower()
            if lowered.startswith(("pip install", "uv tool install", "npm install", "docker run", "cargo install")):
                data.install_commands.append(stripped)
            if self._looks_like_claim(stripped):
                normalized = " ".join(stripped.strip("# -*`|").split())
                if normalized and normalized not in seen_claims:
                    seen_claims.add(normalized)
                    data.claims.append(UrlFact("README上の性能・評価主張", normalized, "README", "medium"))
        if "mcp" in readme_lower:
            data.use_cases.append("MCP（Model Context Protocol：AIツールに外部機能を接続する仕組み）連携の候補")
        if "cli" in readme_lower or "command" in readme_lower:
            data.use_cases.append("コマンドラインツールとしての利用")
        if "web ui" in readme_lower or "streamlit" in readme_lower:
            data.use_cases.append("Web UIまたはGUIからの利用")
        if "disclaimer" in readme_lower or "responsib" in readme_lower:
            data.risks.append("READMEに免責・責任範囲に関する記述があります。利用前に該当箇所を確認してください。")
        if "osint" in readme_lower:
            data.risks.append("OSINT（公開情報調査）用途です。個人情報・同意・法令・利用規約に注意してください。")


    def _looks_like_claim(self, line: str) -> bool:
        stripped = line.strip()
        lowered = stripped.lower()
        if not stripped or len(stripped) > 220:
            return False
        if stripped.startswith("|") and stripped.endswith("|"):
            return False
        if set(stripped) <= {"|", "-", ":", " "}:
            return False
        signal_words = [
            "benchmark",
            "faster",
            "reduction",
            "accuracy",
            "recall",
            "precision",
            "performance",
            "f1",
            "tokens",
            "x fewer",
            "× fewer",
        ]
        has_signal = any(word in lowered for word in signal_words)
        has_number = any(ch.isdigit() for ch in stripped)
        return has_signal and has_number

    def _license_name(self, repo_json: dict[str, Any]) -> str:
        license_obj = repo_json.get("license") or {}
        return str(license_obj.get("spdx_id") or license_obj.get("name") or "未確認")

    def _freshness_score(self, iso_date: str | None) -> float:
        if not iso_date:
            return 0.4
        try:
            updated = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
            days = max((datetime.now(timezone.utc) - updated).days, 0)
            if days <= 30:
                return 1.0
            if days <= 180:
                return 0.85
            if days <= 365:
                return 0.7
            if days <= 730:
                return 0.5
            return 0.3
        except ValueError:
            return 0.4
