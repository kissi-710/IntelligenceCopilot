# Vue設計

この資料はVueの実装を対象とする。業務要求、状態遷移、API契約はここでは決めない。未確定なら先に仕様と設計を決める (`0-spec-driven-development`)。`javascript.md` を併用し、TypeScriptなら `typescript.md`、マークアップとスタイルは `html.md`、`css.md` も使う。

## 1. 適用条件と版の確認

- `package.json`、ロックファイル、`tsconfig.json`、Vite/Vue CLI等の設定、CIから、`vue`、ルーター、状態管理、テストライブラリの版を確認する。版が不明なままVue 2と3のコードを混ぜない。
- Vue 2は2023年末にサポートが終了している。移行は依頼や仕様がある場合に扱う。
- Composition APIと `<script setup>` はVue 3、2.7で使える (`<script setup>` はVue 3では3.2で正式化)。2.6以前は標準では使えない。

| 項目 | Vue 2 | Vue 3 |
|------|-------|-------|
| 起動 | `new Vue(...)` | `createApp(...)` |
| コンポーネントの `v-model` (既定) | `value` と `input` | `modelValue` と `update:modelValue` |
| 破棄のフック | `beforeDestroy` / `destroyed` | `beforeUnmount` / `unmounted` |
| 同じ要素の `v-for` と `v-if` で優先する方 | `v-for` | `v-if` |
| テンプレートのルート要素 | 1つ | 複数可 |

## 2. 構成

- Options APIとComposition APIは既存の書き方に合わせ、依頼なしに書き換えない。
- 再利用する状態と副作用はcomposable (`useXxx`) に分ける。共有状態は既存の状態管理 (Pinia、Vuex等) に合わせる。
- SSRでは、モジュール直下の可変状態がリクエスト間で共有されないようにする。

## 3. propsとインターフェース

- propsは子で書き換えない。変更はイベントで親へ伝える。オブジェクトや配列の中身の変更も避ける。
- propsは型、必須、既定値を宣言する。Vue 3では `emits` / `defineEmits` も宣言する。
- `defineModel` は3.4以降。
- `defineProps` の分割代入がリアクティブになるのは3.5以降。それより前は `props.x` で参照するか `toRefs` を使う。3.5以降でも、分割した値を `watch` や関数へ渡すときはgetter (`() => x`) にする。
- `v-for` には安定して一意な `:key` を付ける。`v-for` と `v-if` は同じ要素に置かず、`computed` で絞るか要素を分ける。
- TypeScriptの `.vue` の型検査は `vue-tsc` 等、既存の手段で行う。

## 4. エラー処理

- 子孫のエラーは `errorCaptured` / `onErrorCaptured`、全体は `app.config.errorHandler` (Vue 2は `Vue.config.errorHandler`) で扱う。
- これらはVueが呼ぶ処理が対象。自分で登録したタイマーやリスナー、待たれていないPromiseの失敗は個別に処理する。
- 読込中、空、失敗、成功の表示を区別する。

## 5. 状態と非同期

- 計算で得られる値は `computed` にし、その中で副作用や状態の変更をしない。
- 副作用は `watch` / `watchEffect` やイベントハンドラーに書く。
- 非同期のwatchは、古い結果が後から上書きしないよう中断か無効化をする (コールバック引数の `onCleanup`、3.5以降は `onWatcherCleanup` も可)。
- タイマー、リスナー、接続は破棄のフックで解除する。`KeepAlive` 内では `activated` / `deactivated` も考慮する。
- `setup` で非同期のコールバック内に作ったwatcherは自動停止されないため、停止関数を呼ぶ。
- DOMの更新は非同期。更新後のDOMを参照するときは `await nextTick()`。

## 6. 安全性

- `v-html` に信頼しない内容を渡さない。必要ならサニタイズする。
- 利用者の入力をテンプレートとしてコンパイルしない。利用者が内容を書けるDOMにアプリをマウントしない。
- 外部由来のURLを `:href` 等へ渡す前にスキームを検証する。利用者の値をそのままスタイル全体に束縛しない。

## 7. 落とし穴

- `ref` はスクリプトでは `.value`。テンプレートでは最上位のrefが自動で展開される。
- Vue 3の `reactive` は、変数ごと再代入したり、プリミティブ値のプロパティを分割代入したりすると追跡が切れる。`toRefs` や `ref` を使う。
- Vue 3で配列や `Map` の要素にあるrefは自動展開されず、`.value` が必要。
- `reactive` が返すプロキシは元のオブジェクトと `===` にならない。
- リアクティブなオブジェクトのプロパティを `watch` するときはgetter (`() => state.id`) を渡す。
- `watchEffect` が追跡するのは、最初の `await` より前に参照した値だけ。
- Vue 2は後から追加したプロパティ、配列の添字代入、`length` の変更を検知しない。`Vue.set` / `this.$set` や `splice` を使う (Vue 2の制約)。
- Options APIの `data` は関数にする。`methods`、`computed`、`watch` をアロー関数で書くと `this` がインスタンスを指さない。
- Vue 3で宣言していない属性とイベントリスナーは単一ルート要素に引き継がれる。複数ルートでは `v-bind="$attrs"` の先を指定する。
- `scoped` CSSから子の内部へ当てるには `:deep()` (Vue 3、2.7)。古い版の記法は版を確認する。

## 8. テスト

- 既存の構成を優先する。Vue Test Utilsは1系がVue 2、2系がVue 3向け。
- 操作後は `await` でDOM更新を待つ。非同期処理の完了待ちは更新待ちと区別する。
- props、emit、表示、通信の失敗、アンマウント後の解除を確認する。
- 対象の画面幅とブラウザー、タッチ、キーボード、フォーカス、戻る操作を確認する。

## 9. Git管理

`javascript.md` と `typescript.md` に従う。生成先は実際のビルド設定を確認して除外する。

## 10. スタイリング

- 配色・文字・余白の値決定は `1-web-design` の `tokens.md`、部品の構成は `components.md` に従う (値自体は変えない)。
- 手法は既存構成を優先する。追加依存のない `<style scoped>` を既定候補とし、CSS Modules (`<style module>`)、Tailwind等は既存構成があれば合わせる。
- クラスは `class`、条件付きは `:class="{ active: isActive }"` や配列構文。インラインは `:style="{ color: 'red' }"`。
- イベントは `v-on:click` の省略形 `@click`。属性結合は `v-bind:href` の省略形 `:href`。
- トークンのCSS変数は `<style>` 内でそのまま `var(--primary)` を使える (テンプレートは生のCSSのため変換不要)。
- 子コンポーネントへのスタイル透過は `scoped` では `:deep()` (7節の落とし穴と同じ制約)。
