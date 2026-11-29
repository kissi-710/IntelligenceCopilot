# Rust設計

この資料はRust実装だけを対象とする。業務要求、データ契約、API契約はここでは決めない。未確定なら先に仕様と設計を決める (`0-spec-driven-development`)。

## 1. 適用条件と版の確認方法

- `Cargo.toml` の `edition` (省略時は2015) と `rust-version` (最低対応版)、`rust-toolchain.toml`、CI設定を確認する。実環境は `rustc --version` と `cargo --version`。
- editionとコンパイラの版は別物。edition 2024はRust 1.85以降が必要。依頼なしにeditionや最低対応版を上げない。
- 依存の版は `Cargo.lock`、有効なfeature、対象ターゲット、`no_std` の有無を確認する。
- 非同期処理は採用済みのランタイムを確認する。標準ライブラリは非同期ランタイムを提供しない。

## 2. 構成

```text
src/
  lib.rs      # 本体のロジック
  main.rs     # 引数解析、組立、終了コード
  bin/        # 追加の実行ファイル (必要な場合)
tests/        # 公開APIの結合テスト
```

- 公開範囲は最小にする (非公開を基本とし、クレート内共有は `pub(crate)`)。
- featureは追加的に設計する。有効化で既存の機能やAPIが消える作りにしない。
- workspaceやクレートの分割は、依存や公開単位を分ける理由がある場合に行う。

## 3. 型とインターフェース

- 状態は `enum` で表し、無効な組み合わせを作れない型にする。意味の違う同じ型の値はnewtypeで区別する。
- 読むだけの引数は `&str`、`&[T]` などの借用にする。保持する場合は所有型を受け取る。
- 不在は `Option`、失敗は `Result` で返し、特別な値 (`-1`、空文字) で表さない。
- 情報が失われうる変換は `TryFrom` / `try_into` を使う。`as` は範囲外の整数を黙って切り詰める。
- 自分の `enum` の `match` は `_` を安易に使わず、バリアント追加をコンパイルで検出する。
- 静的に型が決まるならジェネリクス、異なる型を実行時に混在させるなら `dyn Trait` にする。
- 公開型やトレイトの変更は互換性を壊しうる。公開enumに拡張の余地が必要なら `#[non_exhaustive]` を検討する。

## 4. エラー処理

- `?` で伝播し、境界で呼び出し側が判別できるエラー型へ変換する。
- ライブラリは `std::error::Error` を実装するエラー型を返し、原因は `source` で辿れるようにする。エラー用クレートは既存の採用に合わせる。
- `unwrap` / `expect` はテストと、破れたらバグである不変条件に限る。`expect` には成り立つはずの理由を書く。
- 回復可能な失敗でpanicしない。`let _ =` で `Result` を捨てる場合は理由を書く。
- FFI境界を越えてpanicを伝えない。`extern "C"` 関数から抜けるpanicは、1.81以降はプロセスがabortし、それより前は未定義動作になりうる。
- `catch_unwind` は `panic = "abort"` では捕捉できない。通常のエラー処理に使わない。

## 5. 資源・メモリ・並行処理

- 資源は所有者の `Drop` で解放する。`Drop` は失敗を返せないため、`BufWriter` などは明示的に `flush` してエラーを確認する。
- `std::process::exit` はデストラクタを実行しない。解放やflushを済ませてから呼ぶか、`main` から戻る。
- スレッド間の共有は `Arc` と、変更するなら `Mutex` / `RwLock` / atomicを使う。`Rc`、`RefCell` はスレッド間で共有できない。
- `RefCell` の借用規則違反は実行時のpanicになる。`Rc` / `Arc` の循環参照は解放されないため `Weak` で切る。
- safe Rustはデータ競合を防ぐが、デッドロックや処理順の競合は防がない。ロック順を固定し、保持範囲を短くする。
- 標準の `Mutex` は保持中のpanicでpoisonされる。回復するか停止するかを決める。
- atomicの `Ordering::Relaxed` は他のデータの読み書きの順序を保証しない。公開と参照にはRelease/Acquire等を使う。
- `async`: Futureは `await` やspawnで駆動されるまで進まない。非同期処理内でブロックせず、ランタイムのブロッキング用の仕組みへ分離する。
- `await` をまたいで同期ロックのガードを保持しない。
- Futureはdropで打ち切られる。`select` やタイムアウトを使う処理は、途中で打ち切られても状態が壊れないようにする。
- タスクのハンドルをdropしたときの挙動 (継続か中止か) はランタイムのAPIで確認する。`std::thread` の `JoinHandle` はdropしてもスレッドが止まらない。

## 6. 落とし穴

- 整数オーバーフローは、既定ではdevビルドでpanic、releaseビルドで回り込み (`overflow-checks` 設定で変わる)。意図に応じ `checked_*`、`wrapping_*`、`saturating_*` を使う。
- 範囲外の添字アクセスと整数の0除算はpanicする。外部入力には `get` や `checked_div` を使う。
- `str::len` はバイト数。文字境界でない位置でのスライスはpanicする。`chars` の単位も表示上の1文字とは限らない。
- `let _ = m.lock();` はガードを保持しない。保持するなら `let _guard = ...;` にする。
- `match` の対象式で作った一時値 (ロックガードを含む) は `match` の終わりまで生きる。`if let` は、edition 2021以前では `else` 節まで生き、2024では `else` の前に破棄される。
- イテレータアダプタは遅延評価。消費しなければ実行されない。
- `HashMap` / `HashSet` の反復順に依存しない。順序が必要ならソートするか `BTreeMap` / `BTreeSet` を使う。
- `f32` / `f64` は `Ord` を実装しない。並べ替えは `total_cmp` (1.62以降) を使う。`NaN` は自身と等しくない。
- 借用エラーを `clone`、`Rc<RefCell<_>>`、`'static` の付与で反射的に消さず、所有者と寿命を見直す。

### unsafe

- safeで書けない箇所に限り、範囲を最小にしてsafeなAPIで包む。safeな呼び出し方で未定義動作が起きないようにする。
- 各 `unsafe` ブロックに `// SAFETY:` で成立条件を書く。`unsafe fn` には呼び出し側の条件を書く。
- `unsafe` でも借用や値の妥当性の規則は有効。参照の別名規則違反、未初期化値の読み取り、無効な値の生成をしない。
- edition 2024では `extern` ブロックに `unsafe extern` が必要で、`std::env::set_var` / `remove_var` の呼び出しは `unsafe` になる。

## 7. ビルドとテスト

- `cargo fmt --check`、`cargo clippy --all-targets`、`cargo test` を基本とし、CIの指定があれば合わせる (rustfmtとclippyは導入が必要な場合がある)。
- featureの組み合わせは対応対象を個別に確認する。`--all-features` だけでは無効時の不具合を検出できない。
- CIで依存の版を固定するには `--locked` を付ける。
- 単体テストは `#[cfg(test)]` モジュール、公開APIは `tests/` に置く。テストは既定で並列実行されるため、ファイル、環境変数などの共有状態を分離する。
- オーバーフローや最適化に関わる処理はreleaseでもテストする。`unsafe` を含むなら、利用できる環境ではMiri (nightly) で確認する。

## 8. Git管理

`target/` を除外する。`Cargo.toml`、`Cargo.lock`、ツールチェーン指定、テストを追跡する (`Cargo.lock` を除外する既存方針があれば従う)。
