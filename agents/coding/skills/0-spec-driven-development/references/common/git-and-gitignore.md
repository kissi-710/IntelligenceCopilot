# Gitと.gitignoreの運用

`.gitignore` は掃除用ではなく、再現性、秘密情報保護、レビュー品質を守る設計成果物として扱う。

## 基本原則

- ソース、仕様、決定、移行、テスト、依存ロック、再現に必要な設定例は追跡する。
- 秘密情報、個人環境、キャッシュ、ビルド生成物、ランタイムデータ、ログ、バックアップは原則追跡しない。
- `.gitignore` はすでに追跡中のファイルには効かない。必要なら機密値を移動し、`git rm --cached <path>` 後に履歴流出も確認する。
- 秘密情報を一度commitした場合、ignore追加だけでは解決しない。資格情報を失効・再発行し、必要なら `git filter-repo` 等で履歴を除去する。
- `git add .` の前に `git status --short --ignored` と `git diff --cached` を確認する。

## 言語非依存の推奨項目

```gitignore
# OS / editor
.DS_Store
Thumbs.db
*.swp
*.swo
.vscode/
.idea/

# Secrets and local settings
.env
.env.*
!.env.example
*.pem
*.key
*.p12
secrets/
credentials/
config.local.*

# Runtime data
logs/
*.log
*.pid
*.sqlite3
*.sqlite3-*
*.db
*.db-*
backups/
exports/

# Test / analysis reports
coverage/
htmlcov/
.pytest_cache/
.mypy_cache/
.ruff_cache/

# Build artifacts
build/
dist/
tmp/
temp/
```

`.vscode/` や`.idea/`をチーム共有する場合、全体を無視せず必要な設定だけallowlistする。SQLiteのスキーマやマイグレーションは追跡し、実データベースは追跡しない。

## Python

```gitignore
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/
.env/
.coverage
coverage.xml
```

追跡するもの: `pyproject.toml`、採用したロックファイル、`requirements*.txt`、DB migration、テスト。

## プレーンHTML/CSS/JavaScript

プレーンWebは通常、HTML/CSS/JS自体がソースなので無視しない。バンドル工程がある場合だけ生成先を無視する。

```gitignore
node_modules/
.npm/
*.tsbuildinfo
bundle/
```

外部ライブラリをvendor管理する方針なら、`vendor/`を安易に無視せず、ライセンスと更新方法を記録する。

## 端末・配備先に固有のもの

```gitignore
# Local runtime data
data/
exports/

# Local settings
config.local.*
.env.local
```

追跡するもの: 設定例、サービス定義や配備の設定、移行とバックアップの手順。実データ、利用者の識別情報、秘密を含むURL、監査ログは追跡しない。ディレクトリ名はプロジェクトに合わせ、ソースを巻き込まないことを確認する。

## 生成AI利用時の追加確認

AIは実行結果や生成物を大量に作るため、次をcommit前に確認する。

- ZIP、PDF、スクリーンショット、パッチ、検証JSONが意図せず入っていないか
- 添付資料や社内文書のコピーが入っていないか
- `.env`、秘密を含むURL、トークン、個人や機器の識別番号が入っていないか
- `node_modules`、仮想環境、DB、ログが入っていないか
- 必要な設計・テスト・設定例・ロックファイルまで無視していないか

## 初期導入手順

1. 技術スタックとランタイム生成物を棚卸しする。
2. リポジトリ直下に`.gitignore`を作る。
3. `git check-ignore -v <path>` で重要ファイルの判定理由を確認する。
4. `git status --short --ignored` で無視対象を確認する。
5. 秘密情報スキャンを実施する。利用可能ならGitleaksやGitHub secret scanningを使う。
6. 初回commit前に別環境でclone相当の再構築が可能か確認する。

## レビュー基準

- 秘密値を含む可能性のあるファイルが追跡されていない
- 依存のロックファイルが理由なく無視されていない
- DB本体は無視、スキーマ・migrationは追跡
- 設定実体は無視、設定例と設定仕様は追跡
- 生成物とソースの区別が説明できる
- 過度に広い `*.json`、`*.csv`、`docs/` などの規則を使っていない
