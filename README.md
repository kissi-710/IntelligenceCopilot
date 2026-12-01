# IntelligenceCopilot

Microsoft 365 Copilot の宣言型エージェントを、コンセプトごとに分けて作るリポジトリです。

> 開発中です。実際の Copilot での動作は未検証です。

## エージェント

| エージェント | 内容 |
|--------------|------|
| [コーディング専用](agents/coding/README.md) | 仕様駆動開発を中心にしたコーディング支援 |
| [ビジネス資料作成](agents/business-materials/README.md) | PowerPoint、Excel、Word、Markdown、インフォグラフの資料作成 (作成中) |

## 構成

| パス | 内容 |
|------|------|
| [agents/](agents/) | エージェントごとの指示、スキル、仕様 |
| [docs/](docs/) | 公式ドキュメントのまとめ ([宣言型エージェント](docs/declarative-agents.md) / [スキル](docs/declarative-agent-skills.md)) |
| `tools/` | 全エージェント共通の開発ツール (追加した場合) |
| [CLAUDE.md](CLAUDE.md) | 開発に使う Claude Code 向けの作業指示 |
