# ルーティング点検 (トリガー評価・軽量版)

6 スキルのうち正しい 1 つが選ばれるかを点検するための、現実的な依頼文の一覧。`skill-creator` のトリガー評価を、スキル同士が競合する宣言型エージェント向けに軽量化したもの。

**使い方**: 実機 (Copilot) でエージェントを作ったら、下の「依頼文」を 1 つずつ投げ、選ばれたスキル (返答 1 行目の現在地や使われた手順) が「期待」と一致するか確かめる。ここからは自動実行できない (Copilot 側にトリガーを外から測る手段がないため)。外れた行は、該当スキルの `description` 末尾の振り分け文を直す。

**ねらい**: 境界 (near-miss) を重点的に試す。キーワードが被るが別スキルが正しい依頼で、`description` の振り分けが効くかを見る。

## should-trigger (素直に当たってほしい)

| # | 依頼文 | 期待スキル | 理由 |
|---|--------|-----------|------|
| 1 | ログイン機能つくりたい。メール認証で、DBはとりあえずSQLite | 0-spec-driven-development | 機能開発。仕様→設計→実装 |
| 2 | この関数長すぎるから分割して読みやすくして | 4-refactoring | 振る舞いを変えず構造を整理 |
| 3 | PowerShellでフォルダ内のcsvを全部1つにまとめる書き方教えて | 3-language-knowledge | 言語固有の書き方の質問 |
| 4 | 作ったページ、スマホで表示が崩れる。見た目整えて | 1-web-design | レスポンシブ・見た目 |
| 5 | このPRレビューして、マージしていいか見て | 2-code-review | 点検。直さず指摘 |
| 6 | テストが落ちる、原因分からん。ログ貼る | 5-troubleshooting | 不具合の原因調査 |
| 7 | (要件を貼って) この仕様で作って | 0-spec-driven-development | 機能開発の起点 |
| 8 | config いじったら起動しなくなった | 5-troubleshooting | 設定起因の不具合 |

## near-miss (キーワードは被るが、期待はこちら)

| # | 依頼文 | 期待スキル | 外れやすい先 | 効かせたい振り分け |
|---|--------|-----------|--------------|-------------------|
| 9 | この画面のボタン、押しても反応しない | 5-troubleshooting | 1-web-design (「画面」) | 見た目でなく不具合 → troubleshooting |
| 10 | レビューして。デザイン的に変じゃないか見て | 1-web-design | 2-code-review (「レビュー」) | 見た目の点検は web-design |
| 11 | この設計レビューして。結合度が高くない? | 0-spec-driven-development | 2-code-review (「レビュー」) | 設計レビュー (Q1〜Q9) は SDD の S4 |
| 12 | コードの重複が多い。指摘して | 2-code-review | 4-refactoring (「重複」) | 「指摘して」= 点検。直すなら refactoring |
| 13 | リファクタリングついでに、このバグも直して | 4-refactoring + 5-troubleshooting | どちらか一方 | 整理は refactoring、バグは troubleshooting に分離 |
| 14 | Reactのstate管理、どのパターンがいい? | 3-language-knowledge | 0-spec-driven-development (「設計」) | 言語固有の作法は language-knowledge |
| 15 | APIのエラー処理を設計したい | 0-spec-driven-development | 3-language-knowledge | まず言語非依存の設計 → SDD。言語別は併用 |
| 16 | 処理が遅い。どこがボトルネックか調べて | 5-troubleshooting | 2-code-review | 「遅い/調べて」= 不具合調査 |
| 17 | うちのSaaSのランディングページ作って | 1-web-design | 0-spec-driven-development | 見た目のみ=web-design。申込ロジックが要るなら SDD |
| 18 | DAXのこの集計式、おかしい。直して | 3-language-knowledge | 5-troubleshooting | 言語固有の式の修正。実行時エラーなら troubleshooting |

## 外れたときの直し方

- その依頼で**選ばれてほしいスキル**の `description` に、口語のトリガー例や場面を足す。
- その依頼で**選ばれてしまったスキル**の `description` 末尾の振り分け文を、境界が分かるよう具体化する (例: 「見た目の点検は 1-web-design」)。
- 直したら `python tools/validate_skill.py --all skills` で字数・制約を確認し、再度この一覧を投げ直す。

## 未確認

- Copilot の `description` 字数上限 (本一覧での最長は 0-spec-driven-development)。
- 複数スキルが同時に読み込まれるか (特に 3-language-knowledge が他と併用されるか)。
