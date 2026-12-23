# Rust

crate は `cargo add --dev` で、サブコマンドは `cargo install` で入れる。

| 種類 | 道具 | 実行例 |
| --- | --- | --- |
| 型・静的検査 | clippy | `cargo clippy --all-targets -- -D warnings` |
| 性質ベース | proptest | `cargo test` から実行 |
| ミューテーション | cargo-mutants | `cargo mutants` |
| 分岐カバレッジ | cargo-llvm-cov | `cargo llvm-cov --branch`。版によっては nightly が必要 |
| unsafe の検査 | Miri | `cargo +nightly miri test` |
| ファジング。任意 | cargo-fuzz | `cargo +nightly fuzz run <target>`。Linux・macOS |
| モデル検査。任意 | Kani | `cargo kani`。Linux・macOS |

## 差分だけに実行する

```bash
git diff <base>...HEAD > git.diff
cargo mutants --in-diff git.diff
```

## 性質ベーステストの書き方

```rust
use proptest::prelude::*;

proptest! {
    #[test]
    fn roundtrip(x in any::<u32>()) {
        prop_assert_eq!(decode(encode(x)), x);
    }
}
```

- 見つかった反例は `proptest-regressions/` に保存される。コミットして再発を防ぐ。
- 整数のオーバーフローは debug ビルドでしか panic せず、release では黙って wrap する。release の挙動が結果に影響するなら `checked_*`・`wrapping_*` の選択を確かめる。

## 注意

- `unsafe` を含む変更は Miri を通す。Miri が対応しない FFI 等は未実施として書く。
- Kani は小さな関数の範囲を区切った全入力について性質を証明できる。境界処理・インデックス計算に使う。
- Windows では cargo-fuzz・Kani が動かない。WSL か CI で実行する。
