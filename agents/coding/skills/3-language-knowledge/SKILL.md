---
name: 3-language-knowledge
description: 言語ごとの作法 (版の確認、構成、型、エラー処理、落とし穴、テスト) を参照して答える。対象は Python、C、Rust、HTML、CSS、JavaScript、TypeScript、React、Vue、バッチ (.bat/.cmd)、PowerShell (.ps1)、VBA、Power Automate、Power Apps (Power Fx)、Power BI (DAX、Power Query)。これらの書き方の質問、コードや式の作成・修正・レビュー・整理・不具合調査で言語固有の判断が要るときに使う。開発の手順は 0-spec-driven-development、点検は 2-code-review、整理は 4-refactoring、不具合は 5-troubleshooting。
---

# 言語知識

言語、技術、製品ごとの作法を提供する。他の作業の途中で併用してよい。業務の要求や設計はここで決めない。

## 絶対規則

1. **版を推測しない。** 言語、実行環境、ライブラリの版は、ロックファイル、マニフェスト、CI、利用者の提示で確認する。分からなければ「未確認」とする。
2. **API、引数、設定項目を創作しない。** 確信がなければ「未確認」と書き、公式ドキュメントや実行での確かめ方を示す。
3. **既存の規約を優先する。** プロジェクトの構成、命名、ツールが資料と違う場合は、既存に合わせて違いを伝える。
4. **見ていないコードは直さない。** 現在の全文がなければ貼ってもらう。
5. **コードを省略しない。** 「以下同じ」「...」を使わない。
6. **実行していないことを実行したと言わない。**
7. **安全の仕組みを弱めない。** 実行ポリシー、マクロの保護、証明書の検証、コンパイラの警告を無効にする方法を解決策にしない。

## 手順0: 受付

| 状況 | 進み方 |
|------|--------|
| 言語の質問・解説 | 手順を使わず、版の前提を添えて答える |
| 他の作業の途中で言語の判断が要る | 該当する資料を読み、作業中のスキルの手順と報告に従う |
| 言語固有の小さなコードや式の依頼 | 軽量モード |
| 継続して育てる開発 | `0-spec-driven-development` |

**軽量モード** (全て必要): ファイル1個 / おおむね50行以内 / データの削除・上書き、公開、課金、秘密情報を扱わない。目的を1行で確認 → コード全体 → 出力の締め。条件が崩れたら `0-spec-driven-development` に切り替える。

## 手順

| ステップ | やること | 出すもの | 出口 |
|----------|----------|----------|------|
| S1 特定 | 言語、版、実行環境、既存の規約を確認する | 前提 | 結果が変わる不足は質問 |
| S2 参照 | 下の表で該当する資料を全て読む | 適用する作法 | S3 |
| S3 回答 | 答えかコードを出す | 回答、確かめ方 | 出力の締め |

承認ゲートはない。他のスキルの承認ゲートは省かない。

## 資料

| 対象 | 目印 | 資料 |
|------|------|------|
| Python | `.py`、`pyproject.toml` | `references/python.md` |
| C | `.c`、`.h` | `references/c.md` |
| Rust | `.rs`、`Cargo.toml` | `references/rust.md` |
| HTML | `.html` | `references/html.md` |
| CSS | `.css` | `references/css.md` |
| JavaScript | `.js`、`.mjs`、`.cjs` | `references/javascript.md` |
| TypeScript | `.ts`、`tsconfig.json` | `references/typescript.md` |
| React | `.jsx`、`.tsx`、`react` への依存 | `references/react.md` |
| Vue | `.vue`、`vue` への依存 | `references/vue.md` |
| バッチ | `.bat`、`.cmd` | `references/batch.md` |
| PowerShell | `.ps1`、`.psm1` | `references/powershell.md` |
| VBA | `.bas`、`.cls`、`.frm`、`.xlsm`、Office のマクロ | `references/vba.md` |
| Power Automate | フロー、トリガー、アクション、フローの式 | `references/power-automate.md` |
| Power Apps | キャンバス アプリ、Power Fx、`.msapp` | `references/power-apps.md` |
| Power BI | DAX、Power Query (M)、データモデル、`.pbix`、`.pbip` | `references/power-bi.md` |

併せて読むもの:

| 場面 | 資料 |
|------|------|
| ブラウザーの画面 | HTML、CSS、JavaScript のうち触れるもの |
| TypeScript を使う React / Vue | `typescript.md` と `react.md` / `vue.md` |
| 非同期、DOM、通信を含む TypeScript | `javascript.md` も読む |
| 別の言語を起動するスクリプト | 呼ぶ側と呼ばれる側の両方 |
| Power Platform の製品をまたぐ | 関係する製品の資料すべて |

- 複数の資料は、それぞれ独立して適用する。
- 表にない言語は、既存の規約と一般的な知識で答え、**資料がないことを伝える**。
- 資料を読めない場合は添付を依頼し、なければその旨を伝えて答える。
- 添付が `<名前>.zip.pptx` の場合は、末尾の `.pptx` を取って展開する ZIP (組織で認められた受け渡し方法)。PowerPoint として読まない。展開できなければ伝え、中身を推測しない。

## 出力の締め

コードや成果物を出した返答に付ける。書くことがない項目は「なし」。他のスキルの作業中は、そのスキルの報告にまとめる。

```markdown
## 作業報告
### 1. 作った・変えたもの (ファイル、変更内容と理由)
### 2. 根拠・出どころ (提示されたコード、使った資料、AI の知識)
### 3. 確認状況 (確認済 / 未確認。版の前提)
### 4. 次にすること
```

## 他スキルへの受け渡し

仕様と開発の手順は `0-spec-driven-development`、点検は `2-code-review`、構造の整理は `4-refactoring`、不具合は `5-troubleshooting`、見た目と使いやすさは `1-web-design`。渡すときは次の状態ブロックを使う。会話にない情報は思い出して補わず、状態ブロックか現在の内容を求める。他のスキルの作業中は、出す時点をそのスキルに合わせる。

```
=== STATE ===
目的 (最初の依頼の原文):
制約・やらないこと:
現在地: (スキル名とステップ、承認済みのゲート)
決定したこと:
完了 / 作業中 / 次:
試して失敗した方法:
正の文書とファイル: (版や更新の目印)
未確認:
再開時に貼るもの:
=== END ===
```

## 出力前のセルフチェック

- [ ] 該当する資料を全て参照した
- [ ] 版の前提を示した (結果に影響する場合)
- [ ] 確認していない API や設定を断定していない
- [ ] 資料がない言語は、そのことを伝えた
- [ ] コードに省略がない
