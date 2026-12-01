# コーディング専用エージェント

Microsoft 365 Copilot の宣言型エージェントを、コーディング専用に仕上げるためのスキル集です。中心は仕様駆動開発です。

> 開発中です。実際の Copilot での動作は未検証です。

## 構成

| パス | 内容 |
|------|------|
| [AGENT.md](AGENT.md) | エージェントの指示欄に貼る内容。スキルの選び方と共通ルール |
| [skills/](skills/) | スキル本体 |
| [docs/](docs/) | スキルの共通仕様 |
| [../../docs/](../../docs/) | 公式ドキュメントのまとめ ([宣言型エージェント](../../docs/declarative-agents.md) / [スキル](../../docs/declarative-agent-skills.md)) |
| [ISSUE.md](ISSUE.md) | 点検で出た課題と対応状況 |
| [CLAUDE.md](CLAUDE.md) | 開発に使う Claude Code 向けの作業指示 |

## スキル

| スキル | 内容 |
|--------|------|
| [0-spec-driven-development](skills/0-spec-driven-development/SKILL.md) | 仕様決定→設計→実装→検証→文書同期の手順でコードを開発する |
| [1-web-design](skills/1-web-design/SKILL.md) | Web ページと画面のデザインを作成・点検する |
| [2-code-review](skills/2-code-review/SKILL.md) | コードを点検し、根拠と重大度を付けて指摘する |
| [3-language-knowledge](skills/3-language-knowledge/SKILL.md) | Python、C、Rust、HTML、CSS、JavaScript、TypeScript、React、Vue、バッチ、PowerShell、VBA、Power Automate、Power Apps、Power BI の作法 |
| [4-refactoring](skills/4-refactoring/SKILL.md) | 振る舞いを変えずに構造を整理する |
| [5-troubleshooting](skills/5-troubleshooting/SKILL.md) | 証拠で原因を絞り、不具合を直す |

## 使い方

1. 宣言型エージェントの指示欄に `AGENT.md` の内容を貼ります。
2. `skills/` の各フォルダをスキルとして追加します。
   - Agent Builder: フォルダごとに ZIP にしてアップロードします (`SKILL.md` を ZIP の直下に置く)。
   - Agents Toolkit: フォルダのまま追加します。

制限や手順の詳細は [declarative-agent-skills.md](../../docs/declarative-agent-skills.md) を参照してください。

## 開発

スキルを追加・変更するときは [docs/skill-spec.md](docs/skill-spec.md) に従い、`AGENT.md` と仕様の一覧も更新します。
