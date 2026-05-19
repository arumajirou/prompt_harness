# 詳細設計

## アーキテクチャ

```mermaid
flowchart TB
  subgraph Config[設定]
    C1[sources.yaml]
    C2[prompt_profiles.yaml]
    C3[trust_policy.yaml]
    C4[diagram_styles.yaml]
    C5[export_targets.yaml]
  end

  subgraph Data[データ]
    D1[raw]
    D2[normalized]
    D3[scored]
  end

  subgraph Core[コア処理]
    P1[ConfigLoader]
    P2[TrustScorer]
    P3[PromptBuilder]
    P4[MermaidRenderer]
    P5[PlotlyRenderer]
    P6[HtmlRenderer]
  end

  Config --> P1
  D1 --> D2 --> D3
  P1 --> P2 --> P3
  P3 --> P4
  P3 --> P5
  P4 --> P6
  P5 --> P6
```

## データモデル

### SourceRecord

| フィールド | 内容 |
|---|---|
| title | タイトル |
| url | URL |
| source_type | official_docs, arxiv_preprint, github_repository など |
| summary | 要約 |
| evidence | 根拠・観察メモ |
| tags | 分類タグ |
| metrics | stars, likes, downloads など |

### PromptProfile

| フィールド | 内容 |
|---|---|
| explanation_depth | basic, deep, step_by_step |
| tone | clear, technical, educational |
| diagrams | flowchart, sequence, gantt など |
| research_mode | light, multi_source, with_fact_check |
| output_style | report, html_card など |

## プロンプト合成の順序

1. `prompts/base/role.md`
2. `prompts/base/task.md`
3. `prompts/base/context.md`
4. `prompts/base/constraints.md`
5. `prompts/base/output_format.md`
6. `prompts/packs/*.md`
7. 設定ファイルの差し込み
8. 検証条件の追加

## 図解設計

| 図 | 用途 |
|---|---|
| Flowchart | 全体構成・処理フロー |
| Sequence | エージェント・API・ユーザー間の流れ |
| Gantt | 実装計画 |
| Mindmap | アイデア整理 |
| ER / Class | 設定ファイルやデータ構造 |
| Plotly Bar | スコア比較 |
| Plotly Scatter | 評価軸比較 |

## 信頼度設計

- official_docs: 高
- peer_reviewed_paper: 高
- arxiv_preprint: 中。査読前の可能性を明示する。
- github_repository: 中。実装確認に有効。
- huggingface_trending: 中。流行把握に有効。
- reddit_discussion: 低。仮説生成に使う。
