# React設計

この資料はReactの実装を対象とする。業務要求、状態機械、API契約はここでは決めない。未確定なら先に仕様と設計を決める (`0-spec-driven-development`)。`javascript.md` を併用し、TypeScriptなら `typescript.md`、マークアップとスタイルは `html.md`、`css.md` も使う。

## 1. 適用条件と版の確認

- `package.json`、ロックファイル、`tsconfig.json`、Vite/Webpack、CIから環境を特定する。`react` と `react-dom` の版、利用中のフレームワークを確認する。
- 版で異なる点を確認してから書く。

| 項目 | 条件 |
|------|------|
| フック | 16.8以降 |
| ルート作成 | 18以降は `createRoot`。`ReactDOM.render` は18で非推奨、19で削除 |
| 状態更新のバッチ処理 | 17以前は主にReactのイベントハンドラー内。18以降 (`createRoot`) はPromiseやタイマー内もまとめる |
| `ref` | 19は関数コンポーネントがpropとして受け取れる。18以前は `forwardRef` |
| `defaultProps` / `propTypes` | 19では関数コンポーネントの `defaultProps` と、`propTypes` の実行時検査が使えない |

- Server Componentsは対応するフレームワークの規約に従う。Server Componentでは `useState` や `useEffect` を使えない (`'use client'` の境界を確認する)。
- TypeScriptでは `@types/react` のメジャー版を `react` に合わせる。

## 2. 構成

- 既存の構成を優先する。表示、状態と副作用 (カスタムフック)、通信を、変更理由が異なる範囲で分ける。
- UI移行では、旧画面、イベント、副作用、フォーカス、タイマー、エラー、CSSセレクターの対応表を先に作る。
- UIのみの変更で状態機械、API、永続化、業務ルールを変えない。
- コンポーネントの中で別のコンポーネントを定義しない (毎回別の型になり、状態が失われる)。

## 3. propsと型

- propsとstateを直接書き換えない。オブジェクトと配列は新しい値を作る。
- propsやstateから計算できる値はstateに持たず、レンダー中に計算する。propsをstateへ複写して同期しない。
- `key` は兄弟内で安定して一意な値にする。並べ替え、挿入、削除があるリストで添字を使わない。レンダーのたびに乱数で作らない。`key` を変えると状態は初期化される。

## 4. エラー処理

- Error Boundaryは描画 (配下のレンダー、ライフサイクル、コンストラクター) の例外用。イベントハンドラー、非同期処理、サーバー描画、境界自身の例外は捕まえないため、個別に処理する。
- Error Boundaryはクラスコンポーネント (`static getDerivedStateFromError` / `componentDidCatch`) か、既存のライブラリで実装する。
- 読込中、空、失敗、成功の表示を区別する。

## 5. 状態と副作用

- フックはコンポーネントかカスタムフックの最上位で呼び、条件、ループ、早期returnの後で呼ばない (19の `use` は条件内で呼べる)。
- レンダーは純粋にする。通信、DOM操作、購読をレンダー中に行わない。
- 利用者の操作で起きる処理はイベントハンドラーに書く。`useEffect` は外部システムとの同期に使う。
- 購読、タイマー、接続はeffectのクリーンアップで解除する。
- 依存配列には参照するリアクティブな値をすべて入れる。lintの抑止で外さず、処理の構造を直す。
- effect内の取得は、クリーンアップで中断するか古い結果を無視する。
- 開発時の `StrictMode` はレンダー等を2回呼び、18以降はeffectの準備と解除も余分に1回行う。実行済みフラグで隠さず、クリーンアップを正しくする。
- `setState` 直後も、実行中の関数内の値は変わらない。前の値に基づく更新は `setX(prev => ...)`。
- 描画に使わない可変値 (タイマーID等) は `useRef`。`ref.current` の変更は再描画しない。
- `useMemo`、`useCallback`、`memo` は性能対策。正しさをそれに依存させず、既存の方針と計測に従う。

## 6. 安全性

- JSXの埋め込み値はエスケープされる。`dangerouslySetInnerHTML` には、信頼できる内容かサニタイズ済みの内容だけを渡す。
- `href` や `src` に渡す外部由来のURLはスキームを検証する。版による防御に頼らない。
- 権限の判定を画面の出し分けだけで済ませない。

## 7. 落とし穴

- `{count && <List />}` は `count` が0だと `0` を表示する。`count > 0 && ...` とする。
- `onClick={handle()}` はレンダー中に実行される。`onClick={handle}` か `onClick={() => handle(id)}`。
- 入力の `value` に `undefined` や `null` を渡すと非制御になる。途中で切り替えず、空は `''`。`value` を渡すなら `onChange` か `readOnly`。
- effect内で、依存する状態を無条件に更新すると無限ループになる。
- 依存配列のオブジェクトや関数がレンダーごとに新しいと、effectが毎回実行される。
- TypeScriptで初期値が `null` の状態は `useState<User | null>(null)` のように型を指定する。

## 8. テスト

- 既存のテスト構成を優先する。内部状態ではなく、利用者に見える結果と操作で確認する。
- 対象の画面幅とブラウザー、タッチ、キーボード、フォーカス、通信の失敗、戻る操作を確認する。
- アンマウント、連打、古い応答の後着、再表示で、購読の重複や状態の混入がないか確認する。
- 本番ビルドでも確認する (`StrictMode` の二重実行は開発時だけ)。

## 9. Git管理

`javascript.md` と `typescript.md` に従う。フレームワークの生成先は、実際の設定を確認して除外する。

## 10. スタイリング

- 配色・文字・余白の値決定は `1-web-design` の `tokens.md`、部品の構成は `components.md` に従う (値自体は変えない)。
- 手法は既存構成を優先する: CSS Modules、styled-components/Emotion等のCSS-in-JS、Tailwind、プレーンCSSのimportのいずれか。未確認の新規は、追加依存のないCSS Modulesか素のCSS importを既定候補とし、新しい外部ライブラリの追加は前提ブロックで確認する。
- JSXの属性名は `className` (`class` でない)、`htmlFor` (`label for` でない)。インラインスタイルはオブジェクト (`style={{ color: 'red' }}`)。
- イベント名はキャメルケース (`onClick`、`onChange`、`onSubmit`) で、値は関数参照 (7節の落とし穴を参照)。
- `aria-*`、`data-*` はHTMLと同じ綴りで渡せる。
- CSS変数 (トークン) は `style={{ '--primary': '#...' }}` で渡すか、グローバルCSSで定義してクラス名で参照する。
