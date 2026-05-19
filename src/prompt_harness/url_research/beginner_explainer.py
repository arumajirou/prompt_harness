from __future__ import annotations

import re

from prompt_harness.url_research.models import UrlResearchResult


class BeginnerExplainer:
    """初心者にも直感的で、導入判断に使える日本語説明を組み立てる。"""

    def build_short_summary(self, title: str, source_type: str, description: str, readme: str = "") -> str:
        profile = self.infer_profile(title, description, readme)
        if profile["essence"]:
            return profile["essence"]
        kind = {
            "github_repository": "GitHub上のソフトウェア開発プロジェクト",
            "official_docs": "公式ドキュメント",
            "arxiv_paper": "研究論文・プレプリント",
            "community_discussion": "コミュニティ上の議論",
        }.get(source_type, "Web上の情報源")
        return f"{title} は、{kind} として調査対象になったURLです。"

    def enrich_result(self, result: UrlResearchResult) -> UrlResearchResult:
        description = str(result.raw_metadata.get("description") or "")
        readme = str(result.raw_metadata.get("readme_excerpt") or "")
        profile = self.infer_profile(result.title, description, readme)
        result.plain_title = profile["plain_title"] or result.title
        result.essence = profile["essence"] or result.summary_short
        result.mental_model = profile["mental_model"]
        result.why_it_matters = profile["why_it_matters"]
        result.how_it_works = profile["how_it_works"]
        result.target_users = profile["target_users"]
        result.decision_guide = self._decision_guide(result, profile)
        result.verification_checklist = self._verification_checklist(result, profile)
        result.quality_warnings = self._quality_warnings(result)
        result.beginner_explanation = self.build_beginner(result)
        result.technical_explanation = self.build_technical(result)
        return result

    def infer_profile(self, title: str, description: str, readme: str = "") -> dict[str, list[str] | str]:
        text = f"{title}\n{description}\n{readme}".lower()
        if any(key in text for key in ["osint", "username", "dossier", "maigret"]):
            return {
                "plain_title": "ユーザー名から公開アカウントを横断確認するOSINTツール",
                "essence": "同じユーザー名が多数のWebサービスに存在するかをまとめて調べ、公開プロフィールの手がかりを一覧化する調査ツールです。",
                "mental_model": "たくさんのサイトを1つずつ手で検索する代わりに、巡回ロボットが『このユーザー名はここにありそう』という候補リストを作るイメージです。",
                "why_it_matters": [
                    "セキュリティ調査や自分の公開露出確認を短時間で行えます。",
                    "HTML、PDF、JSONなどの形式にまとめられるため、調査メモを残しやすいです。",
                    "一方で、他人の情報探索に使えるため、同意・法令・利用規約の確認が必須です。",
                ],
                "how_it_works": [
                    "調べたいユーザー名を入力します。",
                    "ツールが多数のサイトに対して、そのユーザー名のページが存在するかを確認します。",
                    "見つかった候補をレポート形式で整理します。",
                    "結果は誤検知や古い情報を含む可能性があるため、人間が再確認します。",
                ],
                "target_users": ["OSINT調査者", "セキュリティ担当者", "自分の公開情報を棚卸ししたい人"],
            }
        if any(key in text for key in ["code-review-graph", "knowledge graph", "claude code", "token", "mcp", "blast-radius"]):
            return {
                "plain_title": "AIコードレビュー用にコードベースの地図を作るツール",
                "essence": "コード内のファイル、関数、クラス、import、呼び出し関係を地図化し、AIレビュー時に読むべき範囲を絞るための開発支援ツールです。",
                "mental_model": "巨大なプロジェクト全体をAIに丸投げするのではなく、カーナビのように『今回の変更に関係しそうな道筋』だけを案内するイメージです。",
                "why_it_matters": [
                    "AIコードレビューで無駄に大きな文脈を読ませる量を減らせる可能性があります。",
                    "変更の影響範囲をグラフとして見られるため、レビューや調査の入口を作れます。",
                    "README上の削減率や精度は作者主張なので、自分のリポジトリで再検証が必要です。",
                ],
                "how_it_works": [
                    "対象リポジトリを解析して、関数・クラス・importなどを抽出します。",
                    "抽出した関係をローカルの知識グラフとして保存します。",
                    "MCPなどを通じてAI開発ツールに必要な範囲だけを渡します。",
                    "レビュー結果と実際の見逃し・過剰検出を比較して、導入効果を測ります。",
                ],
                "target_users": ["AIコードレビューを使う開発者", "大きめのコードベースを扱うチーム", "レビューコストを下げたいリードエンジニア"],
            }
        if "github" in text:
            return {
                "plain_title": "GitHubリポジトリ",
                "essence": "GitHub上で公開されているソフトウェア開発プロジェクトです。README、ライセンス、更新状況、Issueを確認して導入判断します。",
                "mental_model": "READMEは製品パンフレット、ソースコードは実物、Issueは利用者の困りごと、Releaseは変更履歴として読むと理解しやすいです。",
                "why_it_matters": ["導入前に、何を解決する道具かを把握できます。", "更新状況やライセンスから実務利用の安全性を見積もれます。"],
                "how_it_works": ["READMEを読む", "ライセンスと更新状況を見る", "IssueとReleaseを見る", "小さなサンプルで試す"],
                "target_users": ["技術選定者", "開発者", "調査担当者"],
            }
        return {"plain_title": "", "essence": "", "mental_model": "", "why_it_matters": [], "how_it_works": [], "target_users": []}

    def build_beginner(self, result: UrlResearchResult) -> str:
        why = " ".join(result.why_it_matters[:3])
        steps = " → ".join(result.how_it_works[:4])
        risk = result.risks[0] if result.risks else "導入前に公式情報、更新日、ライセンス、実際の動作を確認してください。"
        return (
            f"{result.essence} {result.mental_model} "
            f"便利な点は、{why} "
            f"基本の流れは「{steps}」です。"
            f"注意点は、{risk}"
        )

    def build_technical(self, result: UrlResearchResult) -> str:
        fact_map = {fact.label: fact.value for fact in result.verified_facts}
        stars = fact_map.get("スター数", "未取得")
        license_name = fact_map.get("ライセンス", "未確認")
        updated_at = fact_map.get("最終更新", "未取得")
        claims = self._compact_claims(result)
        return (
            f"技術的には {result.source_type} として扱います。"
            f"GitHub系なら、スター数={stars}、ライセンス={license_name}、最終更新={updated_at} を導入判断の入口にします。"
            f"ただし、スター数は人気の目安であって品質保証ではありません。"
            f"性能値や削減率などは {claims} "
            f"本番導入前には、ライセンス、Issue、Release、最小サンプル実行、セキュリティ影響を確認してください。"
        )

    def _compact_claims(self, result: UrlResearchResult) -> str:
        if not result.author_claims:
            return "READMEから明確な性能主張を抽出できませんでした。"
        values = []
        for claim in result.author_claims[:3]:
            clean = re.sub(r"\s+", " ", claim.value).strip("# -*`|")
            if clean:
                values.append(clean[:160])
        return "作者・運営者の主張として扱います: " + " / ".join(values) + "。"

    def _decision_guide(self, result: UrlResearchResult, profile: dict[str, list[str] | str]) -> str:
        text = f"{result.title} {result.essence}".lower()
        if "osint" in text or "ユーザー名" in result.essence:
            return "自分の公開情報棚卸しや許可済み調査なら有用です。他人の調査、採用・与信・監視目的では、同意、法令、社内規程、サービス規約を先に確認してください。"
        if "コード" in result.essence or "review" in text or "graph" in text:
            return "AIレビューの文脈削減や影響範囲分析の候補です。導入前に、自社リポジトリでトークン削減率、見逃し率、過剰検出、CI/CDとの相性を検証してください。"
        return "まず小さなサンプルで動作確認し、ライセンス、更新頻度、Issue、代替ツールを比較してから導入判断してください。"

    def _verification_checklist(self, result: UrlResearchResult, profile: dict[str, list[str] | str]) -> list[str]:
        checklist = [
            "READMEの主張と実際のサンプル実行結果が一致するか",
            "ライセンスが用途に合うか",
            "最近のRelease、Issue、Pull Requestが健全か",
            "作者主張の性能値を自分のデータで再現できるか",
            "失敗時の影響、誤検知、見逃しのリスクを説明できるか",
        ]
        if result.author_claims:
            checklist.insert(0, "README上の数値主張を、作者主張として分離して検証する")
        if result.risks:
            checklist.insert(0, "注意点・免責・法令・利用規約に関わる記述を原文で確認する")
        return checklist

    def _quality_warnings(self, result: UrlResearchResult) -> list[str]:
        warnings: list[str] = []
        if result.author_claims and not result.uncertain_claims:
            warnings.append("性能値・削減率・精度は、外部検証がない限り『作者主張』として扱ってください。")
        if any("OSINT" in risk or "個人情報" in risk for risk in result.risks):
            warnings.append("個人情報に関わる調査は、目的・同意・保存期間・共有範囲を明確にしてください。")
        if result.trust_score >= 0.9 and result.risks:
            warnings.append("信頼度スコアが高くても、倫理・法務・運用リスクは別軸で判断してください。")
        return warnings
