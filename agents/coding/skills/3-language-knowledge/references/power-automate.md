# Power Automate設計

この資料は Power Automate の実装だけを対象とする (クラウド フロー中心、デスクトップ フローは要点)。業務要求、承認経路、データ契約はここでは決めない。画面操作、保存、実行は利用者が行う。

## 1. 前提の確認

回答前に、不足するものを利用者に聞く。

- フローの種類 (自動、インスタント、スケジュール、デスクトップ)、ソリューション内かどうか。所有者のライセンス。クラウド フローの上限は原則として所有者のプランで決まる。カスタム コネクタには premium か試用ライセンスが要る
- 環境 (開発、テスト、本番)、データ ポリシー (DLP)、使うコネクタと接続アカウント。データソース、件数、1 日の実行数、重複実行や取りこぼしの影響

## 2. 構成と命名

- 順序: トリガー、入力検証、`Try` スコープ、`Catch` スコープ。名前は目的が分かるものにし、規則を揃える (例: `Act_UpdateOrder`、`Var_Count`)。式はアクション名を参照するため、名前は式を書く前に決める。後で改名した場合は参照する式を確認する。
- 再利用や分割は子フローにする。親子は同じソリューションに直接作る。子は手動トリガーと応答アクションを持つ。組み込みと Dataverse 以外の接続は、子フローの実行専用ユーザー設定で埋め込み接続にする。環境で変わる値は環境変数、接続は接続参照にする。

## 3. 式

式の引数はカンマ区切り。null になりうる項目は `?[...]` と `coalesce` で受ける (空文字は null ではない)。

```text
coalesce(triggerOutputs()?['body/Title'], '(未入力)')
convertTimeZone(utcNow(), 'UTC', 'Tokyo Standard Time', 'yyyy-MM-dd')
```

トリガー条件は `@` で始める。複数の条件はすべて満たす必要がある (いずれかなら `@or(...)`)。

```text
@greater(triggerOutputs()?['body/Amount'], 100)
```

項目のパスはコネクタごとに違う。実行履歴の出力で確認してから式を確定する。

## 4. エラー処理

- `Catch` の実行条件 (Run after) に失敗とタイムアウトを指定する。`result('Try')` を Filter array で絞り、失敗アクションを特定する。対象はスコープ直下のアクション。
- 通知や記録の後、失敗扱いにする場合は Terminate で状態を Failed にし、メッセージを残す。再試行ポリシーは一時障害向け。指数間隔を基本にする。作成や送信は、再試行や再実行で重複しないよう、一意キーの存在確認などを入れる。
- 組織で使える場合は、エラー監視に Application Insights も検討する。

## 5. 性能と制限

| 項目 | 値 (Low は無料や Microsoft 365 付属などの区分) |
| --- | --- |
| アクション数 / 入れ子 / 変数 / Switch のケース | 500 / 8 / 250 / 25 |
| 式の文字数 | 8,192 |
| 実行期間、履歴の保持 | 30 日 (承認待ちも含む) |
| 同期の要求と応答 | 120 秒 |
| メッセージ サイズ | 100 MB (チャンク対応時 1 GB) |
| Apply to each の項目数、ページネーション件数 | Low 5,000 / その他 100,000 |
| Apply to each の並列度 | 既定 1、最大 50。入れ子の内側は順次 |
| Until の反復 | 既定 60、最大 5,000 |
| 再試行の既定 | Low は最大 2 回、Medium と High は最大 12 回 |

- 要求数の 24 時間上限 (移行期間の値): Low 10,000、Medium 200,000、High 500,000。再試行とページネーションも数える。コネクタ固有の上限も確認する。
- エラーの継続や常時の調整 (throttling) は 14 日で停止される。90 日起動しないフローも停止されうる (premium や容量ライセンスは対象外)。絞り込みはサーバー側 (フィルター クエリ、列の限定、トリガー条件) で行う。
- SharePoint の Get items は既定 100 件。Top Count は 5,000 まで。超える場合はページネーション。5,000 件超のリストではフィルターしても 0 件になることがあるため、ページネーションを確認する。
- 並列ループ内で変数を追加・増減すると結果が不定になりうる。順次にするか変数を使わない。
- トリガーの同時実行制御は、有効にするとトリガーを作り直さない限り戻せない。並列度 (1 から 100) は設定値を確認する。待機枠は 10 + 並列度、SplitOn は 100 項目まで。
- ポーリング型トリガーは、停止中のイベントを再開時にまとめて処理する。Webhook 型は停止中のイベントを処理しない。

## 6. セキュリティと権限

- 秘密値を式やアクションに直接書かない。Azure Key Vault (コネクタまたはシークレット型環境変数) を使う。機微な入出力は、該当する各アクションとトリガーで Secure inputs と Secure outputs を有効にする。
- HTTP 要求トリガーは Microsoft Entra ID 認証にし、呼び出せる相手を絞る。URL は秘密として扱う。共同所有者は実行履歴の閲覧、編集、削除、接続の利用ができる。実行だけの人はインスタント フローの実行専用共有にする。
- 埋め込み接続は接続アカウントの権限で動く。利用者本人の権限にする場合はProvided by run-only user にする。データ ポリシー違反のフローは停止し、実行中でも失敗する。反映は最大 24 時間。回避策は案内せず、管理者に相談させる。

## 7. デスクトップ フロー

- 既定ではエラーで停止する。アクションの On error (再試行など)、`On block error`、`Get last error` を使う。無人実行には Process ライセンスが要る。Windows 10/11 はサインイン中のセッション (ロック中も) があると実行できない。昇格権限では動かない。画面解像度の差を確認する。
- 機密変数は表示とログを隠すもので、直書きした値は守れない。パスワードを直書きしない。別の変数に代入すると機密指定は原則引き継がれない。

## 8. テスト

- テスト環境とテスト用の宛先・データで実行する。送信、削除、更新は、対象件数と宛先を確認してから有効にする。正常、0 件、null、上限超え、失敗 (`Catch` の動作)、同時起動、再実行を確認する。
- 実行履歴の入出力で確認し、保存できただけでは動作確認済みとしない。

## 9. 変更管理と移行

- ソリューションで開発し、他環境へはマネージドで配布する。フローは接続参照を使う。有効化するユーザーは、全接続の所有者か使用権限が要る。環境変数は定義をソリューションに含め、値は移行先で設定する。値は 2,000 文字まで。変更の反映に最大 1 時間かかることがある。
- 削除すると実行中と待機中の実行は取り消される。オフにした場合は完了まで続く。

## 10. 回答時の注意

- 新旧デザイナーと表示言語で名称が違う。画面の表示名を聞き、英語名を併記する。
- 式、実行履歴のエラー本文、アクション名を貼ってもらう。秘密値と個人情報は伏せてもらう。ライセンス上限は変わるため、判断に影響する場合は最新の公式ページを確認させる。

## 出典 (確認日 2026-11-30)

- https://learn.microsoft.com/en-us/power-automate/limits-and-config , https://learn.microsoft.com/en-us/power-automate/customize-triggers
- https://learn.microsoft.com/en-us/power-automate/guidance/coding-guidelines/ (error-handling, optimize-power-automate-triggers, implement-parallel-execution, use-consistent-naming-conventions, use-secure-inputs-outputs-triggers)
- https://learn.microsoft.com/en-us/power-automate/create-child-flows , https://learn.microsoft.com/en-us/power-automate/create-team-flows
- https://learn.microsoft.com/en-us/azure/logic-apps/workflow-definition-language-functions-reference , https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-control-flow-loops
- https://learn.microsoft.com/en-us/sharepoint/dev/business-apps/power-automate/guidance/working-with-get-items-and-get-files
- https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference , https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables
- https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention , https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm
- https://learn.microsoft.com/en-us/power-automate/desktop-flows/ (errors, run-unattended-desktop-flows, manage-variables)
