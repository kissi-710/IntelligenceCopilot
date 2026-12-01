# Python設計

この資料はPython実装だけを対象とする。業務要求、ユースケース、状態遷移、データ契約、API契約はここでは決めない。未確定なら先に仕様と設計を決める (`0-spec-driven-development`)。HTML、CSS、JavaScriptの設計は `html.md`、`css.md`、`javascript.md` を別途使用する。

## 1. 環境固定

- `pyproject.toml`、ロックファイル、CI、配備設定からPython版と依存版を確定する。
- 開発、テスト、CI、本番など、対象にある環境の差を環境表にする。
- 設定は起動時に一度読み、型、範囲、相互制約を検証する。
- 秘密値は環境変数または外部設定へ置き、設定例にはダミー値だけを置く。

## 2. 推奨責務

```text
app/
  config.py
  context.py
  logging_config.py
  domain/
  services/
  repositories/
  adapters/
  interfaces/
main.py
tests/
```

- domain: 業務規則と不変条件
- services: ユースケースの実行順序
- repositories: 永続化と行変換
- adapters: 通信、通知、ファイル、外部サービス、機器
- interfaces: CLI、HTTP等の入力境界
- context/main: 依存の組立とライフサイクル

小規模処理では不要な抽象層を増やさず、変更理由が異なる責務だけを分離する。

## 3. 型とインターフェース

- 公開境界には型注釈を付ける。
- 外部I/Oは `Protocol` またはABCで契約を表し、本番の実装とモックを差し替える。
- 辞書のキーが契約ならTypedDict、値に不変条件があるならdataclassや値オブジェクトを検討する。
- `Any`、曖昧な `dict[str, object]`、戻り値の意味を変える `None` を安易に増やさない。

## 4. 例外とログ

- 例外は入力不正、状態競合、外部依存、安全停止、内部不具合に分類する。
- 責務境界で固有例外へ変換し、`raise ... from exc` で原因を保持する。
- `except Exception` で継続しない。最上位では終了、通知、安全停止のために捕捉してよい。
- `logging.getLogger(__name__)` を使い、handler設定はエントリーポイントだけに置く。
- event名、correlation_id、operation、resultを構造化して記録する。
- 秘密値、認証ヘッダー、識別番号、個人情報をログへ出さない。

## 5. 並行処理とライフサイクル

- import時にスレッド、DB接続、外部への接続を開始しない。
- 共有状態はLockまたはRLockで守り、ロック範囲と取得順序を決める。
- タイマーには世代番号や状態IDを持たせ、古いタイマーを無効化する。
- 停止時にスレッド、接続、ファイルなどの資源を確実に解放する。
- 再試行は一時障害だけに限定し、回数、間隔、最終失敗を残す。

## 6. SQLite (使う場合)

- 接続ごとに `PRAGMA foreign_keys = ON` を設定する。
- 業務上の一意性をUNIQUE、CHECK、部分インデックスでも守る。
- transaction境界をユースケースと一致させる。
- migrationは冪等性、既存データ補正、バックアップ、ロールバックを持つ。
- SQLite本体ではなくDDL、migration、fixtureをGit管理する。

## 7. 外部機器やOSに依存する処理 (ある場合)

- 依存する操作を `Protocol` / ABCで定義し、本番の実装とモックで引数、戻り値、例外の契約を一致させる。
- 接続先、番号、しきい値、上限は設定にする。
- 操作後は `try/finally` で安全な状態に戻す。
- 状態を取得できない場合は「不明」として区別し、正常扱いしない。
- 実行環境の判定はFactoryかcomposition rootに集約する。

## 8. 落とし穴

- 可変の既定引数は定義時に一度だけ作られる。`None` を既定にして関数内で生成する。ループ内のlambda/関数は変数を実行時に参照する。値を固定するなら既定引数か `functools.partial` を使う。
- `[[0] * n] * m` は同じ行を共有する。内包表記で作る。反復中のlist/dictは要素を増減しない。
- `is` は `None` など同一性の判定に使い、値の比較は `==` にする。floatは `math.isclose`、10進の厳密計算は文字列から作る `Decimal` にする。aware/naiveの日時を混ぜない。UTC現在時刻は `datetime.now(timezone.utc)` (`utcnow()` は3.12で非推奨)。
- テキストの `open` は `encoding` を明示する (省略時の既定は版と環境で変わる)。`csv` は `newline=""` を指定する。
- `with sqlite3.connect(...)` はcommit/rollbackだけで接続を閉じない。`close()` する。
- `assert` は `-O` で除去されるため入力検証に使わない。信頼できないデータに `pickle`、`eval` を使わず、PyYAMLは `safe_load` にする。外部入力を含むコマンドは `shell=True` を避けて引数リストで渡し、`timeout` と戻り値の確認を付ける。
- asyncio: `create_task` の戻り値は参照を保持する。`async def` 内の同期ブロッキング処理は `asyncio.to_thread` (3.9以降) 等へ逃がし、`CancelledError` は握りつぶさない。
- `x += 1` は原子的と仮定しない。`multiprocessing` を使う入口は `if __name__ == "__main__":` で守る (開始方式はOSと版で異なる)。
- 標準ライブラリや依存と同名のファイル (`logging.py` 等) を作らない。

## 9. テスト

- pure domain、service、repository、adapter contractの順でテストする。
- `pytest` 等の採用は既存構成を優先する。
- モックと本番のアダプターに同一の契約テストを適用する。
- 時刻、乱数、通信、外部機器を注入可能にする。
- 回帰テストでは戻り値だけでなくDB、副作用、例外、ログを確認する。
- 自動テストの成功と、対象の実行環境での確認を区別する。

## 10. Git管理

`__pycache__/`、仮想環境、coverage、実DB、ログを除外する。`pyproject.toml`、採用したロックファイル、migration、テスト、設定例は追跡する。
