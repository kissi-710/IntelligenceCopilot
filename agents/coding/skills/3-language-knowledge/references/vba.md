# VBA設計

対象は Office の VBA (`.bas`、`.cls`、`.frm`、マクロを含む文書)。例は主に Excel。業務要求や設計はここで決めない。

## 1. 適用条件と版の確認
- アプリ、版とビット数 (「ファイル」のアカウントからバージョン情報)、Windows か Mac か、保存先 (ローカル、共有、OneDrive / SharePoint)、参照設定を確認する。
- `Application.Version` の `16.0` は Office 2016 以降の複数の製品で共通。これだけで機能の有無を判定しない。
- `VBA7` は Office 2010 以降で真。`Win64` は 64 ビットの Office で真 (OS のビット数ではない)。
- Mac では ActiveX や Windows API に依存する処理 (`Scripting.Dictionary` を含む) が使えない。
- 64 ビット対応: `Declare` には `PtrSafe` を付ける。ハンドルとポインターは `LongPtr` にする。
- `Long` を一律に置換しない。引数、戻り値、構造体の各項目を API の定義と照合する。
- `LongLong` は 64 ビット環境だけで使える。
```vba
#If VBA7 Then
    Private Declare PtrSafe Function GetForegroundWindow Lib "user32" () As LongPtr
#Else
    Private Declare Function GetForegroundWindow Lib "user32" () As Long
#End If
```

## 2. 構成
- 全モジュールの先頭に `Option Explicit` を書く。
- 標準モジュールは入口と処理、クラスは状態を持つもの、シートやフォームのコードはイベントの受付に分ける。
- `Select` / `Activate` に頼らず、ブックとシートを修飾する。修飾のない `Range`、`Cells` は標準モジュールではアクティブシートを指す。`ThisWorkbook` (コードがあるブック) と `ActiveWorkbook` を区別する。
```vba
With ThisWorkbook.Worksheets("Data")
    lastRow = .Cells(.Rows.Count, 1).End(xlUp).Row
    values = .Range(.Cells(1, 1), .Cells(lastRow, 3)).Value
End With
```

## 3. 変数と型
- `Dim a, b As Long` の `a` は `Variant`。変数ごとに型を書く。
- 行番号や件数は `Long` (`Integer` は 32,767 まで)。金額は `Currency` などを検討し、`Double` の等値比較を避ける。引数の既定は `ByRef`。変更しない値は `ByVal` を明示する。
- オブジェクトの代入は `Set`。`Find` などは `Nothing` を確認してから使う。複数セルの `.Value` は添字が1始まりの2次元配列。1セルは配列にならない。
- セルのエラー値は `IsError` で先に判定する。

## 4. エラー処理
変更したアプリの設定は、成功時も失敗時も元の値に戻す。
```vba
Public Sub RunUpdate()
    Dim prevEvents As Boolean
    prevEvents = Application.EnableEvents
    On Error GoTo Fail
    Application.EnableEvents = False
    ThisWorkbook.Worksheets("Data").Range("A1").Value = Now
CleanExit:
    On Error Resume Next
    Application.EnableEvents = prevEvents
    Exit Sub
Fail:
    MsgBox "Error " & Err.Number & ": " & Err.Description, vbExclamation
    Resume CleanExit
End Sub
```
- `On Error Resume Next` は失敗を想定する1操作に限り、直後に結果を確認して `On Error GoTo 0` かハンドラーに戻す。
- `On Error` 文は `Err` を消去する。番号と説明は先に控える。独自のエラーは `Err.Raise vbObjectError + <番号>` で出し、下位で握りつぶさない。
- `ScreenUpdating`、`Calculation`、`DisplayAlerts` も同じ方法で復元する。

## 5. 文字コードと改行
- 実行時の文字列は Unicode だが、エディター上のコードはシステムの ANSI コードページ (日本語環境は CP932)。表せない文字は直接書かず `ChrW` で作る。
- `Open` / `Print #` / `Line Input #` は ANSI として読み書きする。UTF-8 は `ADODB.Stream` (Windows) の `Charset = "utf-8"` を使う。この方法の書き出しは BOM が付く。
- エクスポートしたモジュールは CP932、CRLF として扱う。UTF-8 や LF に変えて取り込むと、文字化けや取り込みの失敗が起きる。
- `MsgBox`、イミディエイトウィンドウ、`Dir` は ANSI にない文字が `?` になる。画面の `?` だけで値が壊れたと判断せず `AscW` で確認する。`AscW` は `Integer` を返し、`&H8000` 以上の文字は負になる。

## 6. 破壊的操作の安全策
- マクロの変更は元に戻す操作で戻せないものとして扱う。削除や一括上書きの前に控えを保存し、件数と対象を確認する。
- `Kill`、`RmDir`、行やシートの削除は、空でないことと対象の範囲を検証する。ワイルドカードで消さない。
```vba
Public Sub DeleteOutputFile(ByVal baseFolder As String, ByVal fileName As String)
    If Len(baseFolder) = 0 Or Len(fileName) = 0 Then Err.Raise vbObjectError + 513, , "Empty path"
    If fileName Like "*[\/:*?]*" Then Err.Raise vbObjectError + 514, , "Invalid file name"
    Dim target As String
    target = baseFolder & "\" & fileName
    If Len(Dir(target)) = 0 Then Exit Sub
    Kill target
End Sub
```
- 未保存のブックの `ThisWorkbook.Path` は空。OneDrive / SharePoint では URL になることがあり、`Dir` や `Kill` に渡せない。
- 保存先は存在を確認してから上書きする。`DisplayAlerts = False` は確認を省くので範囲を最小にする。行の削除は下から上へ繰り返す。
- マクロの保護を緩める設定 (すべて有効化、VBA プロジェクトへのアクセスの信頼、ブロックの安易な解除) を解決策にしない。署名や配布方法は管理者の方針に従う。
- パスワードや接続の秘密値をコードに書かない。SQL は値を連結せず、パラメーターで渡す。

## 7. 落とし穴
- `And` / `Or` は短絡評価しない。`Nothing` の確認と参照は `If` を分ける。
- `Round`、`CLng` は端数 0.5 を偶数側に丸める。四捨五入が必要ならシート関数の `WorksheetFunction.Round` を検討する。
- `Range.Find` は一部の指定が前回の値を引き継ぐ。`LookIn`、`LookAt`、`SearchOrder`、`MatchByte` を明示する。
- 戻り値を使わない呼び出しで引数を `( )` で囲むと、式として評価されて渡る (`Call` を付ける構文の `( )` は引数リスト)。
- 日付は `DateSerial` で作る。文字列からの変換は地域設定に依存する。大量のセルは1つずつ読み書きせず、配列でまとめる。

## 8. テスト
- 「デバッグ」のコンパイルを通す。対象に両方あるなら 32 ビットと 64 ビットで確認する。条件コンパイルの片方は、もう片方の環境では検証されない。
- 計算はシート操作から分け、引数と戻り値で確認する (`Debug.Assert` やテスト用プロシージャ)。
- 控えのファイルで、0件、1件、大量、空セル、エラー値、非表示行、フィルター中、途中失敗後の設定の復元を確認する。

## 9. Git管理
- モジュールをエクスポートして追跡する。文書本体はバイナリで差分が読めないため、ソースとの対応を決める。
- `.frm` は対になる `.frx` と一緒に扱う。`.gitattributes` で `*.bas`、`*.cls`、`*.frm` を `text eol=crlf`、`*.frx` を `binary` にする。
- `~$*`、控え、実データ入りの文書は除外する。
