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

- 有効なスキルは 8 個 (上限いっぱい): `0-spec-driven-development` / `1-web-design` / `2-code-review` / `3-language-knowledge` / `4-refactoring` / `5-troubleshooting` / `6-test-authoring` / `7-security-review`。実際の Copilot での動作は未検証。
- 2026-12-01 に、ユーザー指示で設計 (`0-spec-driven-development`)・リファクタ (`4-refactoring`)・コードレビュー (`2-code-review`) の設計思想を具体化し、`3-language-knowledge` に JS→TS 移行のお手本を追加した。`design.md` は既に 141/100 行で超過済み (ISSUE.md M6) のため触らず、`design-review.md` (44→51行) に原則名 (依存性逆転・単一責任・YAGNI・開放閉鎖) と「原則の最小例」節を追加。既存の「単純さを既定にする」「Q6とQ7は綱引き」という歯止めは維持し、「原則は判断の道具であり、原則を満たすための新しい層をデフォルトにしない」と明記して過剰設計化を防いだ。`4-refactoring/references/techniques.md` (37→43行) にFowlerのカタログ用語 (Extract Function/Class, Guard Clause, Decompose Conditional, Replace Conditional with Polymorphism) と Before/After 例3件を追加。`2-code-review/references/checklist.md` (56→60行) の可読性観点に単一責任・低結合高凝集の用語を紐付け。`3-language-knowledge/references/typescript.md` (60→77行) に既存節番号を変更せず末尾に「## 9. 段階的移行 (JS→TS)」を新設 (allowJs/checkJs共存、strictフラグの段階導入順、any→unknown、型定義のないパッケージへのdeclare module)。新規ファイルは作らず既存ファイルへの追記のみ。AGENT.md・docs/skill-spec.mdは変更不要と判断 (スキル一覧・担当範囲表は変わらない)。実機未検証。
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
- 2026-12-01 に、ユーザー指示で新規スキル `6-test-authoring` (テストの設計・作成、実行方法の整備、結果の判定) と `7-security-review` (脅威分類ごとの本格的な脆弱性レビュー、OWASP的カテゴリ: 入力検証/認証認可/暗号秘密管理/依存関係/ログ監査/設定ミス) を追加し、6個→8個 (上限) にした (フェーズC)。6-test-authoring は S1対象確認→S2テスト設計 (G1)→S3実行依頼→S4結果判定、絶対規則7個、参照 `references/test-design.md`。7-security-review は S1範囲→S2点検→S3検証、ゲートなし、絶対規則7個、参照 `references/threats.md`。`AGENT.md` のスキル一覧表・紛らわしい場合表、`docs/skill-spec.md` の担当範囲表に2行ずつ追加し、既存5スキルの「担当しない」列に新スキルへの相互参照を追記。`2-code-review/references/checklist.md` の「テスト」節に「存在チェックのみ、作成は6-test-authoring」、「セキュリティ」節に「通常点検の最低限、本格分析は7-security-review」の注記を追加 (checklist.md自体の4項目・テスト観点は変更せず維持)。実機未検証。
- 2026-12-01 に、ユーザー指示で宣言型エージェントのスキル制限を公式ドキュメント (`declarative-agent-skills`、`agent-builder-add-skills`) で再確認した。スキル数上限8個、SKILL.md本文2万字未満、AGENT.md指示欄8,000字、ファイル数350、フォルダ階層3、Agent Builder ZIP最大50MB/1ファイル25MB、Agents Toolkitアプリ全体10MB、エージェント間の再利用不可、いずれも `docs/declarative-agent-skills.md` (2026-11-28確認) の記載から変更なし。`name`/`description` の字数制限と `references/` が実際に参照される仕組みは依然として公式ページに記載がなく未決事項のまま。この結果、フェーズC (新規スキル2個追加で6→8個) の計画はそのまま成立する。
- 2026-12-01 に、ユーザー指示で実装 (`0-spec-driven-development`)・リファクタ (`4-refactoring`)・デバッグ (`5-troubleshooting`) の3スキル間の責任境界を点検し、非対称な記述を2件直した。(1) `docs/skill-spec.md` の担当範囲表で、`0-sdd`↔`4-refactoring`、`4-refactoring`↔`5-troubleshooting` には相互参照があるのに `5-troubleshooting`→`4-refactoring` が欠けていたため、`5-troubleshooting` の「担当しない」列に「不具合のない構造的な問題の整理 (`4-refactoring`)」を追加。(2) `5-troubleshooting/SKILL.md` の「他スキルへの受け渡し」節には「構造の整理は4-refactoring」とあったが、依頼を最初に分類する手順0受付表に対応する行がなかったため追加。(3) `0-spec-driven-development/SKILL.md` のS5実装「課題として記録する」が具体的に何を指すか不明瞭だったため、「本格的な整理が要るなら `4-refactoring` へ渡す」と明記。4-refactoring絶対規則2「見つけた不具合は直さず記録する」、5-troubleshooting手順0「仕様が決まっていない→0-sdd」は元から明確で変更不要と判断した。実機未検証。
- 2026-12-01 に、ユーザー指示で `1-web-design` を React/tsx・Vue 対応に改修した (フェーズA。素のHTML/CSS固定だったのを、新規作成は既定 React/tsx 推奨に変更、既存の素HTML/CSSをReact/tsx・Vueへ変換する移行モードも追加、Vueも同時対応)。役割分担は「1-web-design = 色・文字・余白のトークン値・レイアウト型・a11y基準のwhat」「3-language-knowledge の react.md/vue.md = JSX/Vue構文・属性名・スタイリング手法のhow」とし、両ファイルに新設「## 10. スタイリング」節を追加 (各86行、100行以内)。`1-web-design/SKILL.md` の手順0受付表に移行モード行、S1に出力形式確認、S2に移行時の対応表作成、S3に出力形式の承認項目、S4に形式別実装分岐、セルフチェックに1行を追加。`references/tokens.md`・`components.md`・`checks.md` には大きな書き換えをせず、JSX/Vueでの書き方は3-language-knowledgeを使うという誘導の1〜2行のみ追記。`1-web-design/SKILL.md` は166行となり150行ガイドラインをさらに超過するが、ユーザー承認により許容する (既存のreferences/4ファイル超過と同様の扱い)。`tools/validate_skill.py --all skills` は行数を検査対象にしていないため合格可否には影響しない。実機未検証。
- 2026-12-01 に、ユーザー指示で「コード理解用のわかりやすいコメント」をコードを出す全スキル共通の方針にした (1-web-design の React/Vue 対応と新規スキル2個追加は別フェーズとして後回しにし、今回はこのコメント方針のみ実装)。`0-spec-driven-development` の `readable-code.md` の「## コメント」節を、WHY限定の方針から「まとまりごとの短い要約 (WHAT) + WHY」に書き換え、自明な行の言い換え禁止で水増しを防いだ。`AGENT.md` の「全回答の品質基準」に1行追加。コードを出す主体スキル (`4-refactoring` S3実施、`5-troubleshooting` S4修正と検証 [新設]、`1-web-design` S4実装) に参照の一文を追加。`0-spec-driven-development` は S5実装が既に `readable-code.md` を参照していたため変更不要。絶対原則9・`4-refactoring` 絶対規則7の「要求外の整形をしない」との緊張は、「標準の出力仕様であり要求外の変更には当たらない」と `readable-code.md` に明記して解消した。AGENT.md は実測 5,675+約90字。効果は実機未検証。
- 2026-12-01 に、ユーザー指示で前提と計画 (PLAN) を強化した (Claude Code の plan mode との比較で、承認の強制力・選択肢提示の形式・STATE 連携の3点が弱いと判明)。(1) 承認は「OK」「承認」「進めて」等の明確な返答のみとし、得るまで次に進まないことを明記 (既存の承認基準行を参照し複製を避けた)。曖昧な返答は選択を絞って聞き直し、前提ブロックを無視した具体的な指示は前提への回答として吸収し残りの未確定点だけ再確認する動きを追記。(2) 「決めてほしい選択」を A/B 等のラベル＋一言トレードオフ＋推奨の形式に改め、無回答なら推奨案を「仮」で進め確定を催促する既定動作を明記。(3) STATE ブロックに「前提の確認: 承認済み／未承認／対象外」の1行を追加 (AGENT.md・assumptions-and-plan.md・chat-harness.md・skill-spec.md・5 スキルの SKILL.md の計8ファイルを同期)。AGENT.md は実測 5,675 / 8,000 字。宣言型エージェントはツールで強制停止できないため、効果は実機未検証 (ISSUE.md に記録)。
- 2026-12-01 に、ユーザーからの指摘 4 件を直した。(1) `power-apps.md` の委任 (Data row limit) の上限を、11-30 の照合時に誤って「10,000」→「2,000」へ書き換えてしまっていたのを、公式ページ (`delegation-overview`、本日再取得) で既定 500・設定可能範囲 1〜10,000 と再確認し、元の記述に戻した。「全15ファイル照合済み」の記録は、この1件の誤りが見つかった以上過信できないため撤回し、他の14ファイルは未再照合として残す (再照合は未着手、必要なら別途実施)。(2) 「他スキルのファイルは参照できない」という安全側の前提に反していた、スキル名でなくファイル名で他スキルの資料を指す記述を7か所 (`1-web-design/SKILL.md` 4か所、`components.md`・`tokens.md` の冒頭、`react.md`・`vue.md` の10節、`4-refactoring/SKILL.md`、`5-troubleshooting/SKILL.md`、`AGENT.md` の前提と計画) 直し、スキル名＋「使えなければ参照していないと報告する」の形にした。コメント方針は `AGENT.md` の「全回答の品質基準」（既に自己完結した記述がある）を指すだけにし、属性名・イベント名など必須の最小情報は `1-web-design/SKILL.md` に直接埋め込んだ。(3) 読み手が Microsoft 365 Copilot であるのに Claude 固有の言い回しが残っていた3件を直した: `distinctive.md` の「CLAUDE.md」→「プロジェクトの規約」、同ファイルの両テーマ設計が `data-theme` 切替を既定にしていたのを「指定や既存の仕組みがあるときだけ」に限定、`assumptions-and-plan.md` の「Claude の plan mode に相当する動き」を削除。(4) `AGENT.md` の前提と計画 (PLAN) で「承認を得るまで進まない」と言った直後に「曖昧な返答は推奨案を仮で進める」と矛盾していたのを、`assumptions-and-plan.md` 側の正しい二段階 (曖昧な返答はまず選択を絞って聞き直す→それでも選ばれない場合のみ仮で進める) に合わせて修正した。実機未検証。
- 2026-12-02 に、ユーザー指摘「ドキュメントのライフサイクルについての言及が薄い」を受け、仕様・設計・指摘表・計画書・テスト設計書・脅威分析結果など成果物文書の版付け・陳腐化判定・削除/統合/分割の規則を補強した。`0-spec-driven-development/references/common/document-governance.md` (28→55行) に「版とアーカイブの付け方」(版は整数連番、旧版ファイル名は`<元のファイル名>.v<旧版>`)と「文書のライフサイクル」(新規作成・更新・陳腐化の判定・削除/統合/分割) の2節を新設。従来 (d)削除/統合/分割の手順が `spec-driven-workflow.md` (ISSUE M6で肥大化を指摘済みの付録) にしかなかったのを、主経路の `document-governance.md` に引き上げ、`0-spec-driven-development/SKILL.md` のS2・S7末に参照の一文を追記 (既存行への追記のみで行数は増やさず)。成果物を持つ `2-code-review`・`4-refactoring`・`6-test-authoring`・`7-security-review` の4スキルに、再点検・承認後の対象変化を検知する陳腐化トリガーを1文ずつ追記 (版付けは`0-spec-driven-development`を参照する形)。`3-language-knowledge` は単独の成果物を持たないため対象外とし、`docs/skill-spec.md`の「全スキルで揃える書き方」に横断規約として1項目追加。`AGENT.md` は字数余裕 (8,000字中残り約1,780字) を将来のために残す判断で変更しなかった。`ISSUE.md` にM13として記録し「対応済 (実機未検証)」とした (M6自体は未解消のまま)。実機未検証。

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
- [x] 追加するコーディング用スキルの要否 (2026-12-01 に `6-test-authoring`・`7-security-review` を追加し 8 個 (上限) になった。空きはなし。実機未検証)。
- [ ] 言語知識の資料を公式ドキュメントと照合する (2026-11-30 に全15ファイル照合済みとしたが、`power-apps.md` の委任上限で誤記が見つかり [2026-12-01 修正済み]、「全15照合済み」の記録自体は撤回。power-apps.md 以外の14ファイルは未再照合。残: 14ファイルの再照合、ほかに足す言語の要否)
- [ ] `3-language-knowledge` が他のスキルと同時に読み込まれるか
- [ ] 6 個を宣言型エージェントで試し、正しいスキルが選ばれ、手順が守られるか確認する
- [ ] `1-web-design` の WCAG の数値とブラウザ挙動を公式資料と照合する
