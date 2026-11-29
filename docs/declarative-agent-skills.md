# 宣言型エージェントのスキル (公式ドキュメントのまとめ)

- 出典: [Skills in declarative agents](https://learn.microsoft.com/en-us/plugins/declarative-agent-skills)
- ページの日付: `ms.date` 2026-11-18 / 更新 2026-11-19
- 確認日: 2026-11-28。取得用サブエージェントの報告を元に要約した。正確な文言は原文で確認する。
- 追加で読んだ公式ページ: [Agents Toolkit でのスキル追加](https://learn.microsoft.com/en-us/plugins/build-declarative-agents-add-custom-skills)、[実装方法の選び方](https://learn.microsoft.com/en-us/plugins/build-reuse-skills)

## 1. スキルとは

- 宣言型エージェントに特定の作業を確実にこなさせる、部品化した機能。
- 実体はフォルダ。必須の `SKILL.md` と、任意のリソースファイルやスクリプトで構成する。
- モデルは、作業に必要になったときだけ内容を読み込む (progressive disclosure)。
- 指示欄の 8,000 字制限を超える詳しい手順を持たせられる。

## 2. 構成

- `SKILL.md`: YAML front matter に名前 (name) と説明 (description)、続けて手順。**手順は 2 万字未満**。
- 任意: テンプレートや参照データなどのリソース、スクリプト、補助フォルダ。

## 3. 制限 (エージェント専用スキル)

| 項目 | Agent Builder | Agents Toolkit |
|------|---------------|----------------|
| スキル数 | 8 | 8 |
| 形式 | ZIP (最大 50MB) | フォルダ。ZIP 非対応 |
| ファイルの大きさ | 1 ファイル 25MB | スキル単位の制限なし。アプリ全体で 10MB |
| ファイル数 | 全スキル合計 350 | 全スキル合計 350 |
| 追加方法 | 完成した ZIP。個別ファイルからの組み立ては不可 | フォルダ全体を追加または取り込み |
| 階層の深さ | 3 まで | 3 まで |
| エージェント間の再利用 | 不可 | 不可 |

この表は WIQD (Work IQ Dev Tools) の制限ではない。

## 4. 使えるファイル形式

- 指示・リソース: `.json` `.xml` `.yaml` `.yml` `.ini` `.config` `.utf8` `.docx` `.doc` `.docm` `.pdf` `.txt` `.rtf` `.md` `.ppt` `.pptx` `.ppsm` `.xlsx` `.xls` `.xlsm` `.csv` `.tsv` `.html` `.htm` `.png` `.jpg` `.jpeg` `.gif` `.bmp` `.log`
- スクリプト・実行ファイル: `.py` `.js` `.mjs` `.cjs` `.ts` `.mts` `.sh` `.bash`

## 5. スクリプトの実行環境 (サンドボックス)

| 項目 | 内容 |
|------|------|
| ネットワーク | 実行時は不可 (ブラウザ利用中を除く) |
| パッケージの追加 | 不可。用意済みのものだけ |
| 認証つきの通信 | 不可 |
| コネクタ、API プラグイン、MCP サーバー | エージェントは使えるが、スクリプトから直接は呼べない |

用意されている主なもの (更新で変わりうる):

| 分野 | パッケージ・ツール |
|------|--------------------|
| 文書・表 | python-docx、python-pptx、openpyxl、xlsxwriter、docx、pptxgenjs、LibreOffice、Pandoc |
| PDF | pypdf、pymupdf、pdfplumber、reportlab、pdf-lib、pdfjs-dist、Poppler、Ghostscript |
| データ・グラフ | numpy、pandas、scipy、scikit-learn、matplotlib、plotly、seaborn |
| 画像・OCR・音声映像 | pillow、sharp、ImageMagick、Inkscape、pytesseract、ocrmypdf、Tesseract、FFmpeg |
| 開発 | TypeScript、ts-node、Jupyter の部品、Playwright、jq、TeX Live |

## 6. 追加の手順

### Agent Builder

完成した ZIP をアップロードするか、説明文からスキルを作る。手順は Configure → Skills → Add ([declarative-agents.md](declarative-agents.md) の 4 節。[公式ページ](https://learn.microsoft.com/en-us/plugins/agent-builder-add-skills) は 2026-11-30 に確認)。

### Agents Toolkit

前提: Agents Toolkit の CLI か VS Code 拡張。マニフェストは **v1.9** が必要。環境変数 `TEAMSFX_AGENT_SKILLS` を `true` にする。

```powershell
[System.Environment]::SetEnvironmentVariable("TEAMSFX_AGENT_SKILLS", "true", "User")
```

設定後は VS Code を完全に再起動する。

```
atk add skill --name skill-name --description description
atk add skill --from PATH_TO_SKILL
atk provision --env local
```

`SKILL.md` は `appPackage/skills/<名前>/` で編集する。プロビジョニングの成功は動作の確認にならないので、対象のエージェントで試す。

### WIQD (コード中心の開発で推奨)

- 追加: `wiqd plugin add skill` (単体プラグイン) / `wiqd agent add skill` (宣言型エージェント。`agent-skills` フラグが必要で、初期はオフ)。
- 検証: `wiqd plugin validate --mode package --package-file "<ZIP のパス>"`。ZIP が Microsoft の検証サービスに送られる。合格は動作の保証ではない。

## 7. 保存と管理

- 秘密度ラベルは保持され、ポリシーが適用される。ユーザー定義の権限と二重キー暗号化は非対応。
- アップロードしたファイルは、テナント内の SharePoint Embedded に保存される。
- 情報バリア (Microsoft Purview) の環境では、管理者はスキル付きエージェントを展開できるが、利用者は自作エージェントにスキルを追加できない。

## 8. 読んだページに記載がないこと

- `name` と `description` の字数や命名の規則 (WIQD プラグインでは、名前をフォルダ名と一致させる)
- どのスキルを選ぶかの仕組みと、ファイルを読む順番
- `SKILL.md` からリソースやスクリプトを参照する書き方
- 長い会話の履歴の扱い
- トラブルシューティング

マニフェストへの登録方法は 2026-11-30 に確認した ([declarative-agents.md](declarative-agents.md) の 5 節)。

## 9. このプロジェクトへの影響 (ここからは Claude の考察)

| 事実 | 影響 |
|------|------|
| 必要なときだけ読み込まれる | 会話喪失に備える常時の規則は、指示欄 (`AGENT.md`) にも置く |
| スクリプトに `.ps1` や `.vba` がない | その言語の知識は、`.md` のリファレンスとして持たせる |
| 一覧に `.zip` がない | スキル内に ZIP を入れ子で持たせない。会話に添付する `.zip.pptx` の扱いは、この一覧からは分からない |
| 実行時の通信とパッケージ追加が不可 | 依存の取得が必要な検証は、利用者の環境で行う手順にする |
| 参照の書き方が不明 | `references/` が読まれるかは実機で確かめる |
