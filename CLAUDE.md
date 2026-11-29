# CLAUDE.md

このフォルダで作業する Claude Code 向けの指示書。

## 目的

**コーディング専用の宣言型エージェント** (Microsoft 365 Copilot) を最強にする。中心の狙いは、スキルとリファレンスの力で改善すること。スキルを実装し、それらを AGENT.md で関連付ける。

2026-11-27 にユーザーが、汎用エージェントからコーディング専用へ方針転換した。

## 成果物

正式な開発物は `AGENT.md`、`skills/`、`docs/` (2026-11-30 ユーザー指示)。

1. コーディング用のスキル (現在は `0-spec-driven-development` と `1-web-design`)。中心は仕様駆動開発 (2026-11-30 ユーザー指示)
2. `AGENT.md`: スキルを関連付けるファイル。読み手は Copilot 側のエージェント。宣言型エージェントの指示欄に貼って使う

`CLAUDE.md` (本書) は Claude Code 向けの作業指示であり、Copilot 向けの内容は `AGENT.md` に書く。

## 制約

- スキルは**最大 8 個** (製品の上限)。空きを埋めることは目的にしない。
- スキルはコーディングに関するものにし、特定の案件に依存しない汎用的な内容にする。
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

実現方法の案 (未承認。`AGENT.md` とスキルには未反映):

1. 1 タスク 1 会話を基本にし、タスク完了時に状態ブロックを出して移行を勧める。
2. 返答の 1 行目に状態の版番号を入れる。
3. 復旧の規則を `AGENT.md` に置く。
4. 状態ブロックを 1 種類にし、制約、やらないこと、直近の判断、失敗した方法、承認済みのデザイン値、最新ファイルの目印を足す。
5. 再開用のファイル一式を `.zip.pptx` にまとめる手順を標準にする。
6. 長い会話、状態ブロックからの再開、古いコードでの修正依頼を試験する。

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

## 現在の状況

- 有効なスキルは 2 個: `0-spec-driven-development` / `1-web-design`。実際の Copilot での動作は未検証。
- 2026-11-30 に、仕様駆動開発を基にする方針で `coding-harness` を `archive/` へ移した。承認ゲート、現在地の行、状態ブロック、変更報告、`.zip.pptx` の手順、原点の保存は仕様駆動開発側に取り込んだ。
- `AGENT.md` は 2 個分を記入済み。コードと Web デザイン以外の依頼は対象外としている。
- スキルの共通仕様と担当範囲は `docs/skill-spec.md`。
- スキルは、ファイル操作や実行ができないチャット型 AI でも動くように書く。
- `archive/` 直下の `AGENT.md`、`docs/`、`skills/` は、対象外にした 6 スキル (`research` / `digest` / `natural-style` / `writing` / `slides` / `review`) と、方針転換前の `AGENT.md`、`skill-spec.md`。
- 仕様駆動開発の参照されていない 25 ファイルは `archive/sdd/detached/unreferenced/` にある (うち 2 テンプレートは複製して戻した)。`archive/sdd/spec-driven-development.zip` は古い内容。
- 2026-11-30 に、remote に上げる準備として `sdd/` を `archive/sdd/` へ移し、`README.md` と `.gitignore` を追加した。push は未実施。

## フォルダ構成

```
IntelligenceCopilot/
├─ README.md         # 人向けの紹介
├─ CLAUDE.md
├─ AGENT.md
├─ .gitignore
├─ docs/
│  ├─ skill-spec.md                # スキルの共通仕様
│  ├─ declarative-agents.md        # 宣言型エージェント全体のまとめ
│  └─ declarative-agent-skills.md  # スキルのまとめ
├─ skills/           # 有効なスキルだけを置く
│  └─ <name>/
│     ├─ SKILL.md      # 手順の本体
│     ├─ references/   # 詳細手順
│     ├─ assets/       # テンプレート (必要な場合)
│     └─ scripts/      # 補助スクリプト (必要な場合)
└─ archive/          # 過去の開発資料 (Git 管理外)
   └─ sdd/              # 仕様駆動開発の旧資料と変更前の控え
```

## 作業ルール

- 未定のスキルを勝手に決めない。名前・役割・中身はユーザーの合意を得てから書く。候補を求められたら、提案であることを明示して出す。
- スキルを追加・変更・削除したら、同じ作業内で `AGENT.md` と `docs/skill-spec.md` も同期する (一覧表、連携先、受け渡し、`README.md`)。本書の「現在の状況」と「未決事項」も更新する。
- Copilot の製品仕様 (ファイル形式、読み込みの仕組み、文字数制限など) は推測で断定しない。公式ドキュメントで確認し、確認できないものは未決事項に残す。
- 文書は日本語、UTF-8 で書き、簡潔に保つ。
- ファイル名 `CLAUDE.md` / `AGENT.md` はユーザー指定。変更が必要に見える場合は先に相談する。

## 未決事項

- [ ] 作成手段 (Agent Builder / Agents Toolkit)
- [ ] `references/` のファイルが実際に参照されるか (公式ページに参照方法の記載がない)
- [ ] Copilot が `.zip.pptx` の添付を受け付け、実行環境で展開できるか
- [ ] 「最強」の定義と、達成を判断する評価方法
- [ ] 主な利用者と利用場面 (使う言語や開発の種類)
- [ ] 追加するコーディング用スキルの要否 (空きは 6)
- [ ] 2 個を宣言型エージェントで試し、正しいスキルが選ばれ、手順が守られるか確認する
- [ ] `1-web-design` の WCAG の数値とブラウザ挙動を公式資料と照合する
