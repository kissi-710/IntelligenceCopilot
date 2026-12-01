# TypeScript設計

この資料はTypeScriptの型と設定を対象とする。業務要求やデータ契約はここでは決めない。未確定なら先に仕様と設計を決める (`0-spec-driven-development`)。実行時の挙動、非同期、DOM、通信は `javascript.md`、フレームワークは `react.md` / `vue.md` を併用する。

## 1. 適用条件と版の確認

- `package.json`、ロックファイル、`tsconfig.json` (`extends` と `references` の先を含む)、Vite/Webpack等の設定、CIから環境を特定する。
- 実際に効く設定は `tsc --showConfig` で確認する。コンパイラーはプロジェクトに入っている版を使う。
- 設定の既定値は版で変わる。省略されている項目の値を推測しない。
- 型検査のコマンドを確認する。project references構成では `tsc -b` が必要な場合があり、`files: []` の親設定に `tsc --noEmit` を実行しても参照先は検査されない。
- esbuild、Babel、Viteの変換は型を取り除くだけで型検査をしない。型検査を別に実行する。

## 2. 構成

- 既存の構成と命名を優先する。型は使う責務の近くに置き、複数の責務で共有する契約だけを分ける。
- ブラウザー、Node.js、テストで `lib` や `types` が異なる場合は設定を分ける。
- `paths` の別名は型解決だけで、出力のimportは書き換わらない。実行側やバンドラーの設定も必要。
- `moduleResolution` が `node16` / `nodenext` のES Modulesでは、相対importに拡張子 (出力側の `.js` 等) が必要。

## 3. 型とインターフェース

- `strict` を緩めない。無効な既存プロジェクトでは、勝手に切り替えず影響を伝える。
- `any` や型アサーションでエラーを隠さず、境界データを検証する。形が不明な値は `unknown` で受けて絞り込む。
- 型は実行時に消える。API応答、`JSON.parse`、保存データ、環境変数は、型ガードや既存の検証ライブラリで実行時に検証する。
- `JSON.parse` と `response.json()` の結果は `any` になる。受けた直後に `unknown` として扱う。
- 排他的な状態は判別可能なユニオン (`{ status: 'ok'; data: T } | { status: 'error'; error: E }`) で表し、任意プロパティの組合せにしない。
- 分岐の漏れは、残りの値を `never` に代入して検出する。
- 公開境界には引数と戻り値の型を明示する。ローカル変数は推論に任せてよい。
- 型を保ったまま形を検査するには `satisfies` (4.9以降)。
- `interface` と `type`、`enum` と文字列リテラルのユニオンは既存の規約に合わせる。

## 4. エラー処理

- `catch` の変数は `useUnknownInCatchVariables` (4.4以降、`strict` に含まれる) が有効なら `unknown`。`instanceof Error` などで絞り込む。
- 呼び出し側が処理すべき失敗は戻り値の型で表すか、例外にするかを既存の方針に合わせる。型は投げる例外を表さない。

## 5. 安全性

- `!` (非nullアサーション)、`as`、`as unknown as T` は実行時の確認をしない。使う場合は根拠を示す。
- エラーの抑止は最小範囲にする。抑止が避けられない場合は `// @ts-ignore` より `// @ts-expect-error` (3.9以降) に理由を添える。
- `skipLibCheck` の追加や `strict` の無効化を、エラーの解決策にしない。

## 6. 落とし穴

- 型ガード (`value is T`) の中身の正しさは検査されない。判定漏れがあると誤った型が通る。
- `noUncheckedIndexedAccess` が無効だと、配列の範囲外や存在しないキーの参照も `undefined` を含まない型になる。この設定は `strict` に含まれない。
- 構造的型付けのため、余分なプロパティを持つ値も代入できる。余剰プロパティの検査は主にオブジェクトリテラルを直接渡す場合に働く。そのまま外部へ送る前に必要な項目を選ぶ。
- `Object.keys` の戻り値は `string[]`。
- `readonly` と `Readonly<T>` は型検査上の制約で、浅い。実行時には書き換えを防がない。
- `exactOptionalPropertyTypes` が無効だと、省略可能なプロパティに `undefined` を代入できる。「キーがない」と区別が必要なら設計する。
- 型だけのimportは `import type` にする。`isolatedModules` や `verbatimModuleSyntax` (5.0以降) の指定があれば従う。

## 7. テスト

- 型検査、テスト、ビルドをそれぞれ実行する。テストの成功は型検査の成功を意味しない。
- 境界の検証は、欠損、型違い、余分な項目、`null` を実行時テストで確認する。

## 8. Git管理

`tsconfig*.json`、手書きの `.d.ts`、ロックファイルは追跡する。`outDir` の出力や `*.tsbuildinfo` などの生成物は除外する。その他は `javascript.md` に従う。

## 9. 段階的移行 (JS→TS)

既存JSを一括で書き換えず、`allowJs`・`checkJs` で共存させながら段階的に型を足す。移行対象ファイルと依存関係の対応表を先に作る (`react.md` のUI移行の対応表と同様)。

- 共存設定: `tsconfig.json` に `allowJs: true`、`checkJs: true` を設定する。移行済みのファイルだけ `.ts`/`.tsx` に改名する。未移行ファイルの誤検出は `// @ts-nocheck` で一時的に止め、移行が済んだら外す。
- strict系フラグは一度に有効化せず、下の順で段階的に導入し、各段階のエラーを解消してから次に進む。`tsc --showConfig` で現在有効な項目を確認し、途中で無効化を後退させない。

| 順 | 設定 | 検出される内容 |
|----|------|----------------|
| 1 | `noImplicitAny` | 型注釈のない暗黙の `any` |
| 2 | `strictNullChecks` | `null`/`undefined` の未処理 |
| 3 | `strictFunctionTypes`・`strictPropertyInitialization` | 関数の型の不整合、未初期化のクラスプロパティ |
| 4 | `strict: true` | 残りを含め一括で有効化 (最終段) |

- `any` は経由点、`unknown` で止める。Before: `function parse(data) { return data.value }`。After: `function parse(data: unknown) { if (data && typeof data === 'object' && 'value' in data) return (data as { value: unknown }).value; throw new Error('invalid') }`。`any` のまま残すとエラーを隠したことと変わらない。
- 型定義のない依存: `@types/<package>` があれば追加する。なければ `.d.ts` に `declare module '<package>'` で使う部分だけ最小限の型を書く。全APIの網羅は不要。
