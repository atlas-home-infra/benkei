# Rust

プロジェクトの規約と設定を優先する。実行環境は[導入手順](../setup/README.md#言語の実行環境)を参照する。

## 検証コマンドの探し方

`Cargo.toml`（workspace・features）、`rust-toolchain.toml`、`clippy.toml`、CI の features の組み合わせ。

設定がない場合の最小の検査: `cargo fmt --check`、`cargo clippy --all-targets -- -D warnings`、`cargo test`。

## 間違えやすい点

- ライブラリのコードで `unwrap`・`expect` を失敗の処理に使わない。
- 整数の桁あふれは release ビルドで既定では検出されない。
- 非同期の処理でロックを保持したまま `await` しない。
- `unsafe` には成り立つ条件を書く。
- features を変えると対象のコードが変わる。
