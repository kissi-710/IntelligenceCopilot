# IntelligenceCopilot

Microsoft 365 Copilot の宣言型エージェントを、コーディング専用に仕上げるためのスキル集です。中心は仕様駆動開発です。

> 開発中です。実際の Copilot での動作は未検証です。

## 構成

| パス | 内容 |
|------|------|
| [AGENT.md](AGENT.md) | エージェントの指示欄に貼る内容。スキルの選び方と共通ルール |
| [skills/](skills/) | スキル本体 |
| [docs/](docs/) | スキルの共通仕様と、公式ドキュメントのまとめ ([宣言型エージェント](docs/declarative-agents.md) / [スキル](docs/declarative-agent-skills.md)) |
| [tools/](tools/) | 開発用スクリプト (スキル検証・ZIP 梱包・無料版 Copilot Chat 用の配布一式の生成) |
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

制限や手順の詳細は [docs/declarative-agent-skills.md](docs/declarative-agent-skills.md) を参照してください。

無料版の Copilot Chat (Agent Builder) 向けには、指示欄の本文とナレッジ (`.txt`) の一式を生成できます。

```
python tools/build_m365_package.py   # dist/m365-copilot-agent/ に生成
```

## 開発

スキルを追加・変更するときは [docs/skill-spec.md](docs/skill-spec.md) に従い、`AGENT.md` と仕様の一覧も更新します。

載せる前の検証と梱包:

```
python tools/validate_skill.py --all skills            # 6 スキル + エージェント全体の制約を検査
python tools/package_skill.py --all skills --pptx      # 各スキルを dist/ に ZIP (.zip.pptx) 化
```
