# CLAUDE.md

このリポジトリで作業する Claude Code 向けの指示書。全エージェントに共通する内容を書く。

## 目的

Microsoft 365 Copilot の**宣言型エージェント**を、コンセプトごとに分けて作る (2026-12-01 ユーザー指示)。中心の狙いは、スキルとリファレンスの力で改善すること。

| エージェント | フォルダ | 個別の指示 |
|--------------|----------|------------|
| コーディング専用 | `agents/coding/` | [agents/coding/CLAUDE.md](agents/coding/CLAUDE.md) |
| ビジネス資料作成 (作成中) | `agents/business-materials/` | [agents/business-materials/CLAUDE.md](agents/business-materials/CLAUDE.md) |

エージェントのファイルを扱う前に、そのフォルダの `CLAUDE.md` を読む。

## 制約

- スキルは**エージェントごとに最大 8 個** (製品の上限)。空きを埋めることは目的にしない。
- ZIP は直接送れない。`<名前>.zip.pptx` として送り、`.pptx` を取って展開する (社内で認められた方法、ユーザー確認済み)。
- `archive/` は過去の開発資料の保管場所。参照せず、アップロード対象にも Git の管理対象にも含めず、依頼がない限り編集しない。

## 設計方針

### 長期会話のコンテキスト喪失に耐える

長い会話で AI が以前の内容を参照できなくなることを前提に設計する。**喪失しても作業が壊れず、新しい会話から再開できる**状態を目指す。

- 会話の記憶を記録にしない。正はプロジェクトの文書、状態ブロック、貼られた現在のコード。
- 必要な情報が会話にない場合は、思い出して補わず、提示を求める。
- AI が喪失に気づけることを前提にしない。
- 常に効かせる復旧の規則は、スキルだけに置かない (`AGENT.md` にも書く)。
- 利用者の保存と貼り直しの手間を小さくする。

## 対象と製品仕様

対象は **Microsoft 365 Copilot の宣言型エージェント** (ユーザー確認済み)。以下は 2026-11-27 に公式ドキュメントで確認した内容。

| 項目 | 制限 |
|------|------|
| スキル数 | エージェントあたり 8 |
| `SKILL.md` | 必須。YAML に `name` と `description`。本文は 2 万字未満 |
| 指示欄 (`AGENT.md` の貼り先) | 8,000 字 |
| フォルダ階層 | 深さ 3 まで |
| ファイル数 | 全スキル合計 350 |
| Agent Builder | ZIP で追加 (50MB、1 ファイル 25MB)。図では `SKILL.md` が ZIP 直下 |
| Agents Toolkit | ZIP 非対応。アプリ全体で 10MB |

- スキルは必要なときだけ読み込まれる。常に守らせる規則は `AGENT.md` にも書く。
- `name` と `description` の字数制限は、確認したページに記載がない。

詳しいまとめ (対応ファイル形式、実行環境、追加手順) は `docs/declarative-agent-skills.md`。宣言型エージェント全体 (指示の書き方、マニフェスト v1.9、作成手段、公開) は `docs/declarative-agents.md` (2026-11-30 確認)。

出典:
- https://learn.microsoft.com/en-us/plugins/declarative-agent-skills (2026-11-28 確認)
- https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/declarative-agent-skills
- https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/agent-builder-add-skills

## フォルダ構成

```
IntelligenceCopilot/
├─ README.md         # 人向けの紹介 (エージェントの一覧)
├─ CLAUDE.md         # 共通の作業指示
├─ .gitignore
├─ docs/             # 製品仕様のまとめ (全エージェント共通)
│  ├─ declarative-agents.md
│  └─ declarative-agent-skills.md
├─ tools/            # 開発ツール (全エージェント共通。必要になったら置く)
├─ agents/
│  └─ <agent>/
│     ├─ README.md     # 人向けの紹介
│     ├─ CLAUDE.md     # このエージェントの作業指示
│     ├─ AGENT.md      # 指示欄に貼る内容
│     ├─ ISSUE.md      # 点検の指摘と対応状況 (必要な場合)
│     ├─ docs/
│     │  └─ skill-spec.md
│     └─ skills/       # 有効なスキルだけを置く
│        └─ <name>/
│           ├─ SKILL.md      # 手順の本体
│           ├─ references/   # 詳細手順
│           ├─ assets/       # テンプレート (必要な場合)
│           └─ scripts/      # 補助スクリプト (必要な場合)
└─ archive/          # 過去の開発資料 (Git 管理外)
   └─ sdd/              # 仕様駆動開発の旧資料と変更前の控え
```

## 作業ルール

- 未定のスキルを勝手に決めない。名前・役割・中身はユーザーの合意を得てから書く。候補を求められたら、提案であることを明示して出す。
- Copilot の製品仕様 (ファイル形式、読み込みの仕組み、文字数制限など) は推測で断定しない。公式ドキュメントで確認し、確認できないものは未決事項に残す。
- 文書は日本語、UTF-8 で書き、簡潔に保つ。
- ファイル名 `CLAUDE.md` / `AGENT.md` はユーザー指定。変更が必要に見える場合は先に相談する。
- 別のエージェントのフォルダにあるファイルは参照しない。共有してよいのは、直下の `docs/`、`tools/`、本書。
- `tools/` のスクリプトは、特定のエージェントのパスを固定せず、対象を引数で受け取る。1 つのエージェントにしか関係しない文書は `agents/<agent>/docs/` に置く。

## 未決事項

個別の未決事項は、各エージェントの `CLAUDE.md` に書く。

- [ ] 作成手段 (Agent Builder / Agents Toolkit)
- [ ] `references/` のファイルが実際に参照されるか (公式ページに参照方法の記載がない)
- [ ] Copilot が `.zip.pptx` の添付を受け付け、実行環境で展開できるか
