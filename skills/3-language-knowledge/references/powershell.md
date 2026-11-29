# PowerShell設計

対象は `.ps1` / `.psm1`。Windows PowerShell 5.1 と PowerShell 7 を区別する。業務要求や設計はここで決めない。

## 1. 適用条件と版の確認
- `$PSVersionTable` の `PSVersion` と `PSEdition` (`Desktop` は 5.1、`Core` は 6以降)、OS、起動元 (`powershell.exe` は 5.1、`pwsh` は 7)、モジュールの版を確認する。
- 前提は `#Requires -Version 5.1`、`#Requires -Modules <名前>` で宣言する。版が未確認なら 5.1 でも動く書き方にする。

| 項目 | 5.1 | 7 |
|------|-----|---|
| `&&` `\|\|`、三項演算子、`??` | 使えない (構文エラー) | 使える |
| `ForEach-Object -Parallel` | ない | ある |
| `$IsWindows` など | ない | ある |
| `Get-WmiObject` | ある | ない。`Get-CimInstance` は両方で使える |
| `curl`、`wget` | `Invoke-WebRequest` の別名 | 別名ではない |
| `ConvertFrom-Json -AsHashtable` | ない | ある |
| バイト単位の読み書き | `-Encoding Byte` | `-AsByteStream` |

## 2. 構成
```powershell
#Requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateNotNullOrEmpty()]
    [string]$InputPath
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
```
- 関数は承認された動詞 (`Get-Verb`) の `動詞-名詞` にし、既存のコマンドや別名と重ねない。
- 同じ場所のファイルは `$PSScriptRoot` を基準にする。カレントディレクトリに依存しない。再利用する関数は `.psm1` に分け、読み込むだけで副作用が起きないようにする。

## 3. 変数と型
- 引数は型と検証属性 (`ValidateSet`、`ValidateRange` など) で制約する。展開しない文字列は単一引用符。プロパティの展開は `"$($item.Name)"`。
- 件数や添字を使う結果は `@( )` で配列にする。0件、1件、複数件で形が変わる。
- 関数内で受けていない出力はすべて戻り値になる。不要な出力は `$null =` で捨てる。
- `null` との比較は `$null -eq $x` の順にする (左辺が配列だと比較は絞り込みになる)。
- `-eq`、`-like`、`-match` は大文字小文字を区別しない。区別するなら `-ceq` など。`$args`、`$input`、`$host`、`$error`、`$matches`、`$home`、`$pid` を独自の変数名にしない。
- 関数は `Copy-Report -Path $p -Destination $d` の形で呼ぶ。`Func($a, $b)` は配列1個を渡す。

## 4. エラー処理
- 継続するエラー (non-terminating) は `catch` に入らない。`-ErrorAction Stop` か `$ErrorActionPreference = 'Stop'` を使う。
- 外部コマンドの失敗は例外にならないのが基本。直後に `$LASTEXITCODE` を確認する。
```powershell
& git status --porcelain
if ($LASTEXITCODE -ne 0) { throw "git failed: $LASTEXITCODE" }
```
- 7.4 以降は `$PSNativeCommandUseErrorActionPreference` (既定は `$false`) で失敗をエラーにできる。0 以外が正常のコマンドに注意する。
- 5.1 で外部コマンドの標準エラーをリダイレクトすると `ErrorRecord` になり、`Stop` の下では正常終了でも停止することがある。
- 空の `catch` を書かない。解放は `finally`、再送出は引数なしの `throw`。失敗は `exit 1` などの 0 以外で呼び出し元に返す。ファイル実行は `-File` を使う。

## 5. 文字コードと改行

| 項目 (既定値) | 5.1 | 7 |
|------|-----|---|
| `Out-File`、`>` | UTF-16LE | BOM なし UTF-8 |
| `Set-Content` | システムの ANSI (日本語環境は CP932) | BOM なし UTF-8 |
| `-Encoding utf8` | BOM あり | BOM なし (`utf8BOM` で BOM あり) |
| BOM なしファイルの読み込み | `.ps1` と `Get-Content` は ANSI | UTF-8 |
| `$OutputEncoding` (外部コマンドへ送る) | ASCII | UTF-8 |

- 5.1 でも動かす日本語入りの `.ps1` は BOM 付き UTF-8 で保存する。
- ファイルの読み書きは `-Encoding` を明示する。設定ファイルなどで既定値が変えられている場合もある。外部コマンドの出力の文字化けは `[Console]::OutputEncoding` と相手の出力形式を確認する。
- `Export-Csv` は 5.1 では `-NoTypeInformation` と `-Encoding` を指定する。

## 6. 破壊的操作の安全策
変更する処理は `SupportsShouldProcess` を付け、`-WhatIf` で確認できるようにする。次は Windows のパスの例。
```powershell
[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param([Parameter(Mandatory)][ValidateNotNullOrEmpty()][string]$Name)
$ErrorActionPreference = 'Stop'

$base = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot 'work')).TrimEnd('\') + '\'
$target = [IO.Path]::GetFullPath((Join-Path $base $Name)).TrimEnd('\')
if (-not $target.StartsWith($base, [StringComparison]::OrdinalIgnoreCase)) {
    throw "Outside base folder: $target"
}
if ($PSCmdlet.ShouldProcess($target, 'Remove recursively')) {
    Remove-Item -LiteralPath $target -Recurse -Force
}
```
- 空の変数、ドライブ直下、基準フォルダー自体を対象にしない。パスは `-LiteralPath` で渡す (`[ ]` がワイルドカードと解釈されるのを防ぐ)。
- 再帰削除の前に、ジャンクションやシンボリックリンクの有無を確認する。`-WhatIf` は .NET のメソッドや外部コマンドには効かない。`ShouldProcess` で囲む。
- 無人実行では確認の入力ができない。`-Confirm:$false` は対象の検証後、意図して指定する。上書き前に `Test-Path -LiteralPath` で確認し、必要なら控えを取る。
- 実行ポリシーの緩和や `Bypass` を解決策にしない。`Get-ExecutionPolicy -List` で状況を確認し、署名や管理者への相談を案内する。
- 外部の値を `Invoke-Expression` に渡さない。外部コマンドは `& $exe @argList` で呼ぶ。秘密値は本体やログに書かない。

## 7. 落とし穴
- `ConvertTo-Json` の既定の深さは 2。入れ子は `-Depth` を指定する。
- .NET のメソッドの相対パスは PowerShell の現在位置と一致しないことがある。絶対パスを渡す。`Format-Table` などの出力は表示用。後続の処理に渡さない。
- 外部コマンドへの引用符や空文字を含む引数は版で渡り方が違う。対象の版で確認する。

## 8. テスト
- 静的解析は PSScriptAnalyzer (`Invoke-ScriptAnalyzer`)、テストは Pester。導入状況と版を確認する。Windows 同梱の古い Pester と 5 系は書き方が違う。
- 対象のすべての版で実行する。0件、1件、複数件、空白と日本語と `[ ]` を含むパス、失敗時の終了コードを確認する。外部への操作はモックと `-WhatIf` で確認し、実環境の確認と区別する。

## 9. Git管理
- `.ps1` の改行と BOM の方針を決め、`.gitattributes` に記録する。BOM を編集で失わない。
- ログ、トランスクリプト、資格情報の出力ファイルを除外する。テストと設定例は追跡する。
