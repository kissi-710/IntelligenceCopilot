# Power Apps設計

この資料は Power Apps の実装だけを対象とする (キャンバス アプリと Power Fx 中心、モデル駆動型は要点)。業務要求、画面遷移の仕様、データ定義はここでは決めない。画面操作、入力、公開は利用者が行う。

## 1. 前提の確認

回答前に、不足するものを利用者に聞く。

- アプリの種類、利用端末、環境 (開発、テスト、本番)、ソリューション内かどうか。データソース (Dataverse、SharePoint、SQL Server、Excel など)、件数と増加見込み、列の型
- コネクタ、データ ポリシー、利用者のライセンス (premium の機能を含むアプリは利用者に Power Apps ライセンスが要る)
- 対象のコントロール名、プロパティ、現在の式、警告やエラー本文
- 作成者の言語設定の小数点記号

## 2. 構成と命名

- 画面名は平易な語にし、末尾を `Screen` にする (例: `Home Screen`)。スクリーン リーダーが読み上げる。コントロールは型の接頭辞とキャメルケース (`btn`、`lbl`、`txt`、`gal`、`frm`、`con`、`cmp`)。
- 変数はグローバル `gbl`、コンテキスト `loc`、コレクション `col`。
- 再利用する値は `App.Formulas` の名前付き数式にする (副作用のある関数と循環参照は不可)。開始画面は `App.StartScreen` で決め、`OnStart` の `Navigate` は使わない。
- 単純な追加・更新はフォーム コントロール、複数画面や対話のない更新は `Patch` を使う。

## 3. 式の書き方

小数点が `.` の言語では引数区切りが `,`、動作の連結が `;`。小数点が `,` の言語では引数区切りが `;`、連結が `;;`。レコードとテーブルの区切りも同様に変わる。関数名、プロパティ名、列挙名は英語。

```power
IfError(
    Patch(Requests, Defaults(Requests), { Title: txtTitle.Text }),
    Notify("保存できません: " & FirstError.Message, NotificationType.Error),
    Navigate('Home Screen')
)
```

- 例は小数点が `.` の場合。テキスト入力の値のプロパティはコントロールの版で異なるため確認する。`Patch` の新規作成は `Defaults`、更新はデータソースから得たレコードを基にする。
- 入れ子の `Filter`、`LookUp`、`ForAll` では `As` か `ThisRecord` で列の参照先を明示する。
- 利用者による `Text` と `Value` の変換は言語に依存する。必要なら言語引数を指定する。

## 4. エラー処理

- 数式レベルのエラー管理は有効のままにする。連結した動作は途中でエラーが出ても後続が実行される。続けてはいけない処理は `IfError` の成功側に置く。
- `ForAll` は 1 件失敗しても残りを実行する。順序と部分成功を前提に、結果を確認する。
- データ更新は `IfError` / `IsError` で戻り値を調べる。フォーム画面では `Errors` も使える。
- `App.OnError` は報告の制御だけで、値の置き換えはできない。握りつぶさず、想定外は `Error(FirstError)` で再送出する。
- 更新の競合は `Refresh` して内容を確認してから再実行する。

## 5. 性能と委任

- 委任できない式は、先頭の 500 件 (Data row limit。既定 500、設定で 1〜10,000 に変更可) だけをローカル処理する。大きいデータでは結果が誤る。上限の引き上げを解決策にしない。テストでは Data row limit を 1 にして、委任漏れを見つける。
- 式の一部でも委任できないと、式全体が委任されない。
- 主な委任不可: `FirstN`、`Last`、`LastN`、`Choices`、`Concat`、`GroupBy`、`Ungroup`、`Collect`、`ClearCollect`。`Filter` 内の列に対する `If`、`*`、`/`、`Mid`、`Len`、`Lower`、`Upper` も不可。
- `Filter`、`LookUp`、`Search`、`Sort`、集計の可否はデータソースごとに異なる。コネクタの公式の委任表を確認する。
- 比較では、レコードの列を左辺に置く。
- 警告が出るのは委任対応のデータソースの式。警告がないことは正しさの保証にならない。`With`、`Set`、`UpdateContext` で取り込んだ値は委任されず、警告も出ない。
- SharePoint: `ID` 列の委任は `=` のみ。システム列は原則不可。`Not` と `IsBlank` は不可 (`列 = Blank()` は委任できるが、空文字の扱いが違う)。
- 大量の `ClearCollect` と `OnStart` への集中を避ける。明示的な列の選択は有効のままにする。独立したデータ取得は `Concurrent` を検討する (動作の数式のみ。引数間の依存は不可。順序は不定)。
- 画面をまたぐコントロール参照を減らす。`OnStart` は完了前に画面が操作可能になりうるため、変数の初期化済みを前提にしない。遅い場合は Monitor で時間のかかる要求を特定する。

## 6. セキュリティと権限

- アプリの共有とは別に、データソース、フロー、接続の権限を確認する。Dataverse はセキュリティ ロールを最小権限で割り当てる。画面の非表示やアプリ内のフィルターは権限制御ではない。データソース側 (ロール、行レベル セキュリティなど) で制限する。
- SQL Server 認証や Windows 認証の接続は利用者と暗黙に共有される。Microsoft Entra 認証を優先する。旧式の暗黙接続はセキュアな暗黙接続へ変え、共有済みの接続を取り消す。
- フローの埋め込み接続は、利用者が直接見られないデータに届くことがある。
- 共有は Microsoft Entra のセキュリティ グループを使う (100 人超は特に)。配布グループには共有できない。共同所有者は編集と再共有ができるため限定する。

## 7. モデル駆動型アプリ

- Dataverse のテーブル、リレーション、フォーム、ビュー、セキュリティ ロールを先に確定する。
- フォームのロジックは業務ルールを優先し、実現できない場合だけ JavaScript のクライアント スクリプトを使う。非推奨のクライアント API を避ける。
- フォーム上の制御だけで、必須の制約や権限を担保しない。

## 8. テスト

- テスト データと、本番相当の権限を持つ一般利用者で確認する。更新・削除は対象件数を確認し、テスト環境で先に試す。
- 0 件、空欄、Data row limit 超え、権限不足、通信エラー、二重押下を確認する。
- Test Studio で自動化できる (作成者か共同所有者)。コンポーネント、コード コンポーネント、入れ子のギャラリー、メディア コントロール、Person 型の列などは未対応。手動テストも行う。Test Studio の同じスイート内では状態が次のケースへ引き継がれる。

## 9. 変更管理と移行

- ソリューションで開発する。開発はアンマネージド、テストと本番はマネージド。マネージド ソリューションを削除すると、含まれるカスタム テーブルと列のデータが失われる。削除前に確認とバックアップを促す。
- 環境差は環境変数と接続参照にする。キャンバス アプリが接続参照を使うのは暗黙共有の接続 (非 OAuth) の場合。カスタム コネクタは移行後に接続の追加し直しが要ることがある。
- 変更後は保存だけでなく公開が要る。

## 10. 回答時の注意

- 「どのコントロールのどのプロパティに入れるか」を式と一緒に示す。
- 区切り記号が不明なら聞く。委任の可否はデータソースと列の型を確認してから述べる。
- 秘密値と個人情報は伏せて貼ってもらう。

## 出典 (確認日 2026-11-30)

- https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/ (delegation-overview, connections/connection-sharepoint-online, connections/sql-server-security, share-app, share-app-resources, create-performant-apps-overview, fast-app-page-load, test-studio, working-with-test-studio)
- https://learn.microsoft.com/en-us/power-apps/guidance/coding-guidelines/code-readability , https://learn.microsoft.com/en-us/power-apps/developer/model-driven-apps/client-scripting
- https://learn.microsoft.com/en-us/power-platform/power-fx/global , https://learn.microsoft.com/en-us/power-platform/power-fx/error-handling
- https://learn.microsoft.com/en-us/power-platform/power-fx/reference/ (function-patch, function-concurrent, object-app)
- https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-connection-reference , https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables
- https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm
