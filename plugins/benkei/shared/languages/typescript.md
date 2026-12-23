# TypeScript・JavaScript

プロジェクトの規約と設定を優先する。実行環境は[導入手順](../setup/README.md#言語の実行環境)を参照する。

## 検証コマンドの探し方

`package.json` の `scripts`・`engines`・`packageManager`、`tsconfig*.json`、lint の設定。ロックファイルに合うパッケージマネージャーを使う。モノレポは workspace の定義から対象を絞る。

設定がない場合の最小の検査: `tsc --noEmit`（TypeScript）と `node --test`。

## 間違えやすい点

- 型は実行時に検査されない。外部の入力は境界で検証する。
- `await` の漏れた Promise は失敗が失われる。
- `||` は `0` と空文字も置き換える。欠損だけなら `??` を使う。
- `number` は大きい整数の精度を失う。`Date` はローカル時刻と UTC を混同しやすい。
- ESM と CommonJS の違いは `type` と `module` の設定で調べる。
