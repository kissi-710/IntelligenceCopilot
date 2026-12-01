# ビジネス資料作成エージェント

PowerPoint、Excel、Word、Markdown、インフォグラフの資料作成に特化した、Microsoft 365 Copilot の宣言型エージェントです。

> 開発中です。実際の Copilot での動作は未検証です。

## 構成

| パス | 内容 |
|------|------|
| [AGENT.md](AGENT.md) | エージェントの指示欄に貼る内容 |
| [skills/](skills/) | スキル本体 (資料、ひな形、スクリプトを含む) |
| [docs/skill-spec.md](docs/skill-spec.md) | スキルの担当と共通の規則 |
| [docs/routing-evals.md](docs/routing-evals.md) | スキル選択の点検表 |
| [docs/research-styles.md](docs/research-styles.md) | 用途別の書き方と流派の調査 |
| [CLAUDE.md](CLAUDE.md) | 開発に使う Claude Code 向けの作業指示と決定事項 |

## スキル

| スキル | 内容 |
|--------|------|
| [0-input-reading](skills/0-input-reading/SKILL.md) | 入力の解釈、読み手と目的、出力形式の決定 |
| [1-powerpoint](skills/1-powerpoint/SKILL.md) | PowerPoint 資料 |
| [2-word](skills/2-word/SKILL.md) | Word 文書 |
| [3-excel](skills/3-excel/SKILL.md) | Excel の報告資料 |
| [4-infographic](skills/4-infographic/SKILL.md) | インフォグラフと図 |
| [5-markdown](skills/5-markdown/SKILL.md) | エディタで管理する Markdown の資料 |
| [6-review](skills/6-review/SKILL.md) | 資料の点検 |

## 使い方

1. 宣言型エージェントの指示欄に `AGENT.md` の内容を貼ります。
2. `skills/` の各フォルダをスキルとして追加します。
   - Agent Builder: フォルダごとに ZIP にしてアップロードします (`SKILL.md` を ZIP の直下に置く)。
   - Agents Toolkit: フォルダのまま追加します。

制限や手順の詳細は [declarative-agent-skills.md](../../docs/declarative-agent-skills.md) を参照してください。
