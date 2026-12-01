# Power BI設計

この資料は Power BI の実装 (データモデル、DAX、Power Query M、発行と権限) だけを対象とする。指標の定義、利用者の範囲、業務要求はここでは決めない。画面操作、入力、発行は利用者が行う。

## 1. 前提の確認

回答前に、不足するものを利用者に聞く。

- ライセンスと容量 (Pro、PPU、Premium / Fabric 容量、共有容量)。接続方式 (Import、DirectQuery、ライブ接続など)、データソース、ゲートウェイ、件数
- テーブル、列、型、リレーション、1 行の粒度、問題のビジュアルのフィルター条件
- 指標の定義と期待値の例、現在の DAX / M、エラー本文

## 2. モデル構成と命名

- スター スキーマを基本にする。ディメンションは絞り込みと分類、ファクトは集計。両者を 1 テーブルに混ぜず、ファクトの粒度を揃える。
- リレーションは一対多を基本にする。ディメンションの一側は一意の 1 列にする。双方向フィルターは最小限にする。メジャー内だけで必要なら `CROSSFILTER`。スライサーの絞り込みはビジュアル フィルター (メジャーが空白でない) を先に検討する。
- 2 テーブル間の有効なリレーションは 1 つ。出荷日などの役割違いは、非アクティブ リレーション + `USERELATIONSHIP` か、役割ごとのディメンションにする (RLS を使う場合は後者を優先)。
- 日付テーブルは、一意、空なし、連続した日付にする (日時型は時刻を統一)。従来のタイム インテリジェンス関数を使う場合は日付テーブルとしてマークする。マークすると自動の日付テーブルに依存する式やビジュアルが壊れうる。
- メジャー、列、テーブルは利用者に意味が分かる名前にする。集計させない列は非表示か既定の集計なしにする。

## 3. 式の書き方

DAX: 集計はメジャーで書く。繰り返す式は `VAR`。分母が 0 や空白になりうる除算は `DIVIDE`、定数なら `/`。

```dax
Sales YoY % =
VAR PrevYear = CALCULATE([Sales], SAMEPERIODLASTYEAR('Date'[Date]))
RETURN DIVIDE([Sales] - PrevYear, PrevYear)
```

- 変数は定義した位置の文脈で評価され、後の `CALCULATE` で再計算されない。
- `CALCULATE` の条件は可能ならブール式にする (`KEEPFILTERS('Product'[Color] = "Red")`)。既存の絞り込みを置き換えるなら `KEEPFILTERS` を外す。複数テーブルの列やメジャーを使う条件はテーブル式 (`FILTER` など)。
- 行単位の列は、可能なら計算列よりソース側か Power Query で作る。

Power Query M: 早い段階で行と列を絞り、並べ替えなど重い処理は後にする。型を明示する。接続先はパラメーターにする。

```powerquery
Filtered = Table.SelectRows(Source,
    each [OrderDate] >= RangeStart and [OrderDate] < RangeEnd)
```

## 4. エラー処理

- M は、手順全体を止めるエラーと、セル単位のエラーを区別する。列の品質などのプロファイルで確認する。
- `try ... otherwise` や `try ... catch (e) => ...` は原因の近くで使う。遅延評価のため、外側の `try` では捕捉できないことがある。
- エラー行の削除や固定値への置換は、件数と理由を確認し、承認がある場合だけにする。
- `Formula.Firewall` は、プライバシー レベルを下げたり無視したりして回避しない。クエリの分割やレベル設定の妥当性を確認する。

## 5. 性能と制限

- 不要な列と行を読まない。補助クエリは読み込みを無効にする。大きい事実表は事前集計を検討する。自動の日付/時刻は非表示テーブルを作りモデルを大きくするため、不要なら無効にする (依存を確認する)。
- クエリ フォールディングを保つ。CSV と Excel はフォールディングしない。対応状況はコネクタと手順による。View Native Query / View data source query などで確認する (表示可否はコネクタによる)。
- 遅いビジュアルは Performance Analyzer で DAX クエリ、DirectQuery、描画の時間を分けて調べる。

| 項目 | 共有容量 (Pro) | Premium / PPU / Fabric 容量 |
| --- | --- | --- |
| スケジュール更新 (1 日) | 8 回 | 48 回 |
| 更新の制限時間 | 2 時間 | 5 時間 (XMLA 経由は別) |
| モデル サイズ | 1 GB まで | SKU による |

- DirectQuery には、返せる行が 100 万行、クエリ応答が 225 秒という制限がある。
- 2 か月間利用がないとスケジュール更新は一時停止する。連続失敗でも無効になる (回数は未確認)。
- 増分更新: `RangeStart` と `RangeEnd` (この大文字小文字、日時型) で絞り、境界の等号は片側だけにする。ソース側で日付の絞り込みが要り、フォールディングを確認する。発行後は PBIX をダウンロードできず、Desktop からの再発行はパーティションとデータを失う。リアルタイムの DirectQuery は Premium 系が必要。

## 6. 発行、権限、セキュリティ

- ワークスペースは管理者、メンバー、共同作成者、閲覧者。閲覧だけの人は閲覧者かアプリで配布する。共有容量の利用者には Pro か PPU が要る。RLS が効くのは閲覧者などの読み取り利用者。管理者、メンバー、共同作成者には適用されない。
- RLS は行の制限だけで、列やテーブルは隠せない (必要ならオブジェクト レベル セキュリティ)。ロールはディメンション側で絞り、有効なリレーションで伝える。動的 RLS は `[UserEmail] = USERPRINCIPALNAME()` の形。対応表の値を実際の戻り値に合わせる。
- 複数ロールの結果は和になる。想定外の値は 0 行になる式にする。
- ロールのメンバーは発行後にサービスで割り当てる。Microsoft 365 グループとサービス プリンシパルは追加できない。
- RLS のロール式の DAX エディターは、地域設定にかかわらず引数区切りがカンマ。
- 「Web に公開」は RLS が使えず公開配信になるため、社内データに使わない。

## 7. テスト

- 既知の合計と件数をソースと突き合わせる。総計行、空白、日付の境界、複数選択を確認する。RLS は Desktop の View as とサービスの Test as role で確認する。後者は自分の ID で評価し、SSO の DirectQuery では使えない。ゲストなどは実際の利用者で確認する。
- 発行後に更新を 1 回実行し、資格情報、ゲートウェイ、所要時間を確認する。

## 8. 変更管理と移行

- 差分管理は PBIP を使う。`.pbi/localSettings.json` と `.pbi/cache.abf` は Git に入れない。外部編集は BOM なし UTF-8。OneDrive / SharePoint へ直接は保存できない。
- 配置パイプライン (Fabric 容量が必要): データ、権限、ロールの割り当て、更新スケジュール、資格情報はコピーされない。データソースとパラメーターは上書きされるため、必要なら配置ルールを設定する。
- 本番への上書き発行や配置の前に、影響するレポートを確認し、テスト用ワークスペースで検証する。

## 9. 回答時の注意

- メジャー、計算列、テーブル、M のどれを、どこに入れるかを明示する。
- DAX の区切り記号は設定で違うことがある (公式の一般説明は未確認)。例はカンマ区切りで示し、利用者の画面を聞く。
- 画面の名称は版と言語で変わるため、英語名を併記する。実データと個人情報は伏せてもらう。

## 出典 (確認日 2026-11-30)

- https://learn.microsoft.com/en-us/power-bi/guidance/ (star-schema, relationships-bidirectional-filtering, rls-guidance, import-modeling-data-reduction)
- https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-date-tables , https://learn.microsoft.com/en-us/dax/best-practices/ (dax-variables, dax-divide-function-operator, dax-avoid-avoid-filter-as-filter-argument)
- https://learn.microsoft.com/en-us/power-query/ (best-practices, query-folding-basics, dealing-with-errors) , https://learn.microsoft.com/en-us/powerquery-m/m-spec-error-handling
- https://learn.microsoft.com/en-us/power-bi/connect-data/ (refresh-data, incremental-refresh-overview) , https://learn.microsoft.com/en-us/power-bi/create-reports/performance-analyzer
- https://learn.microsoft.com/en-us/power-bi/collaborate-share/service-roles-new-workspaces , https://learn.microsoft.com/en-us/fabric/security/service-admin-row-level-security
- https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview , https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/understand-the-deployment-process
