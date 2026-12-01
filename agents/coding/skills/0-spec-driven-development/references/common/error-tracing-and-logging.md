# エラー追跡とログ

## エラー分類

- ValidationError: 利用者入力・設定値が不正
- ConflictError: 現在状態と操作が競合
- DependencyError: データストア、通信、外部サービス、機器など外部依存が失敗
- SafetyError: 継続すると安全性や完全性を損なう
- InternalError: 想定外のプログラム不具合

プロジェクトの既存型があればそれを優先する。同じ情報を例外文字列だけに埋め込まず、code、operation、target、retryable、causeを保持する。

## ログイベント

文章を毎回変えるより安定event名を使う。例:

- `application.started`
- `order.create.requested`
- `order.create.completed`
- `payment.request.failed`
- `database.migration.failed`
- `notification.retrying`

最低限 `timestamp`, `level`, `logger`, `event`, `correlation_id`, `operation`, `result` を持たせる。対象IDは必要最小限にし、個人情報を避ける。

## 例外処理

- 元例外を `raise ... from exc` 等で保持する。
- 再試行は一時障害だけに限定し、回数、間隔、最終失敗を記録する。
- タイムアウトを必ず設定し、無限待ちを避ける。
- finallyやコンテキスト管理で、接続やファイルの解放、トランザクションのrollback、外部機器を安全な状態に戻す処理を保証する。
- 利用者には対処可能な短い文言、運用ログには原因と文脈を出す。

## 検証

- 正常時のログ量が持続運用可能
- 1操作を相関IDで追跡可能
- 異常の原因、対象、再試行、最終結果が分かる
- 秘密値と個人情報が出ない
- ローテーションや実行基盤の機能で、容量や保持期間の上限を持つ
- 二重ハンドラー、同一イベントの重複出力がない
