# IntelligenceCopilot

Microsoft 365 Copilot の宣言型エージェントを、コーディング専用に仕上げるためのスキル集です。中心は仕様駆動開発です。

> 開発中です。実際の Copilot での動作は未検証です。

## 構成

| パス | 内容 |
|------|------|
| [AGENT.md](AGENT.md) | エージェントの指示欄に貼る内容。スキルの選び方と共通ルール |
| [skills/](skills/) | スキル本体 |
| [docs/](docs/) | スキルの共通仕様と、公式ドキュメントのまとめ ([宣言型エージェント](docs/declarative-agents.md) / [スキル](docs/declarative-agent-skills.md)) |
| [CLAUDE.md](CLAUDE.md) | 開発に使う Claude Code 向けの作業指示 |

## スキル

| スキル | 内容 |
|--------|------|
| [0-spec-driven-development](skills/0-spec-driven-development/SKILL.md) | 仕様決定→設計→実装→検証→文書同期の手順でコードを開発する |
| [1-web-design](skills/1-web-design/SKILL.md) | Web ページと画面のデザインを作成・点検する |

## 使い方

1. 宣言型エージェントの指示欄に `AGENT.md` の内容を貼ります。
2. `skills/` の各フォルダをスキルとして追加します。
   - Agent Builder: フォルダごとに ZIP にしてアップロードします (`SKILL.md` を ZIP の直下に置く)。
   - Agents Toolkit: フォルダのまま追加します。

制限や手順の詳細は [docs/declarative-agent-skills.md](docs/declarative-agent-skills.md) を参照してください。

## 開発

スキルを追加・変更するときは [docs/skill-spec.md](docs/skill-spec.md) に従い、`AGENT.md` と仕様の一覧も更新します。
