# CLAUDE.md

このフォルダで作業する Claude Code 向けの指示書。

## 目的

**コーディング専用の宣言型エージェント** (Microsoft 365 Copilot) を最強にする。中心の狙いは、スキルとリファレンスの力で改善すること。スキルを実装し、それらを AGENT.md で関連付ける。

2026-11-27 にユーザーが、汎用エージェントからコーディング専用へ方針転換した。

## 成果物

正式な開発物は `AGENT.md`、`skills/`、`docs/` (2026-11-30 ユーザー指示)。

1. コーディング用のスキル (現在 6 個。一覧は「現在の状況」)。中心は仕様駆動開発 (2026-11-30 ユーザー指示)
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

反映済みの対策 (2026-11-30 ユーザー承認):

1. 状態は会話の外に置く。正は文書と現在のコードで、状態ブロックは目次。
2. 復旧の規則を `AGENT.md` に置く。
3. 状態ブロックは 1 種類 (`=== STATE ===`)。`HANDOFF` は廃止した。
4. 状態ブロックは承認の後、機能や不具合 1 件の完了時、中断時に出す。新しい会話への移行を勧めるのは完了時だけ (任意。2026-11-30 にユーザー指示で絞った)。

未承認の案: 返答の 1 行目に状態の版番号を入れる。再開用のファイル一式を `.zip.pptx` にまとめる手順を標準にする。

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

- 有効なスキルは 6 個: `0-spec-driven-development` / `1-web-design` / `2-code-review` / `3-language-knowledge` / `4-refactoring` / `5-troubleshooting`。実際の Copilot での動作は未検証。
- 2026-11-30 に、ユーザー指示でコードレビュー、言語知識、リファクタリング、トラブルシュートを追加した (名前は「番号と英語名」でユーザー了承)。レビュー、整理、不具合修正は仕様駆動開発から新スキルへ移し、言語資料 3 件は内容を増やさず移した。分担と収録言語は Claude の推奨案で、ユーザーの個別の確認は未取得。
- 2026-11-30 に、仕様駆動開発を基にする方針で `coding-harness` を `archive/` へ移した。承認ゲート、現在地の行、状態ブロック、変更報告、`.zip.pptx` の手順、原点の保存は仕様駆動開発側に取り込んだ。
- 2026-11-30 に、ユーザー指示で言語知識の資料を 12 言語 (1 言語 1 ファイル) に広げ、`AGENT.md` に目印から資料へ誘導する表を追加した。言語の資料は公式ドキュメントと未照合。
- 2026-11-30 に、ユーザー指示で Power Automate、Power Apps、Power BI の資料を言語知識に追加した。
- `AGENT.md` は 6 個分を記入済み。コードと Web デザイン以外の依頼は対象外としている。
- スキルの共通仕様と担当範囲は `docs/skill-spec.md`。
- 2026-11-30 の点検の指摘は `ISSUE.md`。高 4 件と一部の中を対応し、残りは未対応。指摘を直したら状態を更新する。
- スキルは、ファイル操作や実行ができないチャット型 AI でも動くように書く。
- `archive/` 直下の `AGENT.md`、`docs/`、`skills/` は、対象外にした 6 スキル (`research` / `digest` / `natural-style` / `writing` / `slides` / `review`) と、方針転換前の `AGENT.md`、`skill-spec.md`。
- 仕様駆動開発の参照されていない 25 ファイルは `archive/sdd/detached/unreferenced/` にある (うち 2 テンプレートは複製して戻した)。`archive/sdd/spec-driven-development.zip` は古い内容。
- 2026-11-30 に、remote に上げる準備として `sdd/` を `archive/sdd/` へ移し、`README.md` と `.gitignore` を追加した。push は未実施。
- 2026-11-30 に、ユーザー指示で Claude の plan mode 相当の「前提と計画 (PLAN)」挙動を全スキルに入れた (版・環境の認識ミスと認識齟齬を減らし、設計・デバッグ・リファクタで自己判断させない狙い)。止まる条件は「版・実行環境が未確認」または「選択肢がある判断」のどちらか (自明なら止めない。軽量モードと単純な質問は対象外)。前提ブロック (確認できた事実／推測している前提[要確認]／足りない情報／やろうとしている計画／決めてほしい選択) を出して承認を得てから進む。権威は常時ルールとして `AGENT.md` に置き、詳細は `0-spec-driven-development/references/common/assumptions-and-plan.md`、他5スキルは入口に一文を入れて `AGENT.md` の書式を指す (STATE ブロックと同じ分散方式。スキルは別梱包で他スキルのファイルを参照できないため)。AGENT.md は 5,473 / 8,000 字。
- 2026-11-30 に、`skill-creator` 等の実在スキルを参考に指示の質を上げた。(1) 全6スキルの絶対規則/絶対原則に短い「なぜ」を追加 (ルールとゲートは残したまま、弱いモデルの遵守力と応用力を上げる狙い。見本は 1-web-design)。(2) `1-web-design` の `distinctive.md`§4 (配色・書体=S3) と `checks.md` の典型表 (レイアウト・内容=S5) の重複をレーン分割で解消。(3) `0-spec-driven-development` の description に口語トリガー例を追加 (他5つにある「作って」系が無かった穴)。(4) 6スキルのルーティング点検 (トリガー評価の軽量版) を `docs/routing-evals.md` に作成 (実機で投げて誤ルーティングを洗う。自動実行は不可)。
- 2026-11-30 に、ユーザー指示で中身 (そもそもの内容) の事実性を点検した。言語資料は python/powershell/rust/typescript/javascript/react/css/vba/c/batch/html/vue の全12言語ファイルと `design.md`・`checks.md` のWCAG数値を精査し、正確と確認 (版の主張も公式照合: PowerShell `$PSNativeCommandUseErrorActionPreference` 既定 `$false`・7.4 追加は正しい、Rust edition 2024=1.85・panic abort 1.81、TS `satisfies` 4.9、React createRoot 18/render削除19、Vue `defineModel` 3.4・分割代入リアクティブ3.5、C `__STDC_VERSION__` 各値、VBA7=Office2010 等)。誤りは見つからず。
- 2026-11-30 に、ユーザー指示で Power Platform 3種を公式ドキュメントと照合した。power-automate.md は全数値が正確 (アクション500・入れ子8・変数250・Switch25・式8,192字・実行30日・90日停止・同期120秒・メッセージ100MB/チャンク1GB・Apply to each 5,000/100,000・並列1〜50・Until 60/5,000・再試行 Low2/Med-High12 等)。power-bi.md の DirectQuery 100万行/225秒も正しい。power-apps.md に1件の誤りを見つけて修正: 委任の Data row limit の上限を「10,000」→「2,000」(公式の設定上限)。24時間要求上限は移行期間の値として資料側で明示済み。
- 2026-11-30 に、ユーザー指示で「ブラッシュアップする仕組み」を既存スキルに追加した (新スキルは作らず、ゲートで強制)。見た目側は `1-web-design` に `references/distinctive.md` (量産AIデザイン回避・処理の重さの見極め・デザイン方針・汎用デフォルト点検 D1〜D6) を足し、S3 を承認前のゲートにした (絶対規則6・checks.md の C3・セルフチェックも更新)。根幹側は `0-spec-driven-development` に `references/common/design-review.md` (観点 Q1〜Q9: 境界/結合/データ整合/失敗時/並行/過剰設計の排除/縫い目/検証可能性/NFR裏付け) を足し、S4 の G2 承認前に設計レビューを必須化した。指針は実在の `artifact-design` スキルから蒸留。実機未検証。これで `1-web-design` の `references/` は 4 ファイル (目安 1〜3 を超過するが許容)。
- 2026-11-30 に、ユーザー指示で別系統の `copilot` フォルダの「いいところ」を取り込んだ。`tools/` に 3 スクリプトを追加 (`validate_skill.py`: Copilot 制約の自動検証、`--all` でエージェント全体の ≤8 スキル・≤350 ファイル・AGENT.md ≤8000 字も検査 / `package_skill.py`: ZIP・`.zip.pptx` 梱包 / `build_m365_package.py`: 無料版 Copilot Chat 用に AGENT.md→instructions.txt と references→`.txt` ナレッジを生成)。6 スキルは検証合格。長い会話の「引き継ぎバトン」は方針通り `=== STATE ===` に吸収し、STATE へ `使用中の言語資料:` 行を追加、再開は「新しい会話の先頭に貼る+列挙ファイルを貼り直す」運用を明文化した (AGENT.md・chat-harness.md・skill-spec.md・5 スキルの SKILL.md を同期)。

## フォルダ構成

```
IntelligenceCopilot/
├─ README.md         # 人向けの紹介
├─ CLAUDE.md
├─ AGENT.md
├─ ISSUE.md          # 点検の指摘と対応状況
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
│     └─ scripts/      # スキル実行時の補助スクリプト (必要な場合)
├─ tools/            # リポジトリ開発用スクリプト (スキルには同梱しない)
│  ├─ validate_skill.py       # スキル/エージェントを Copilot 制約で検証
│  ├─ package_skill.py        # スキルを ZIP / .zip.pptx 化
│  └─ build_m365_package.py   # 無料版 Copilot Chat 用の配布一式を生成
├─ dist/             # 生成物 (Git 管理外)
└─ archive/          # 過去の開発資料 (Git 管理外)
   └─ sdd/              # 仕様駆動開発の旧資料と変更前の控え
```

`skills/<name>/scripts/` はスキルがチャットで案内する実行時スクリプト (利用者の案件を調べる)。`tools/` は本リポジトリのスキルを作る側のツールで、スキルには同梱せず配布にも含めない。

## 作業ルール

- 未定のスキルを勝手に決めない。名前・役割・中身はユーザーの合意を得てから書く。候補を求められたら、提案であることを明示して出す。
- スキルを追加・変更・削除したら、同じ作業内で `AGENT.md` と `docs/skill-spec.md` も同期する (一覧表、連携先、受け渡し、`README.md`)。本書の「現在の状況」と「未決事項」も更新する。
- Copilot の製品仕様 (ファイル形式、読み込みの仕組み、文字数制限など) は推測で断定しない。公式ドキュメントで確認し、確認できないものは未決事項に残す。
- 文書は日本語、UTF-8 で書き、簡潔に保つ。
- ファイル名 `CLAUDE.md` / `AGENT.md` はユーザー指定。変更が必要に見える場合は先に相談する。

## 未決事項

- [ ] 会話喪失の対策を実機で試す (長い会話、状態ブロックだけでの再開、古いコードでの修正依頼)
- [ ] 作成手段 (Agent Builder / Agents Toolkit)
- [ ] `references/` のファイルが実際に参照されるか (公式ページに参照方法の記載がない)
- [ ] Copilot が `.zip.pptx` の添付を受け付け、実行環境で展開できるか
- [ ] 「最強」の定義と、達成を判断する評価方法
- [ ] 主な利用者と利用場面 (使う言語や開発の種類)
- [ ] 追加するコーディング用スキルの要否 (空きは 2)
- [x] 言語知識の資料を公式ドキュメントと照合する (全15ファイル照合済み。誤りは power-apps.md の委任上限1件のみで修正済み)。残: ほかに足す言語の要否
- [ ] `3-language-knowledge` が他のスキルと同時に読み込まれるか
- [ ] 6 個を宣言型エージェントで試し、正しいスキルが選ばれ、手順が守られるか確認する
- [ ] `1-web-design` の WCAG の数値とブラウザ挙動を公式資料と照合する
