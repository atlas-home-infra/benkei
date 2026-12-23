# Go

プロジェクトの規約と設定を優先する。実行環境は[導入手順](../setup/README.md#言語の実行環境)を参照する。

## 検証コマンドの探し方

`go.mod`（`go` の版）、`.golangci.yml`、build tags。

設定がない場合の最小の検査: `gofmt -l .`、`go vet ./...`、`go test ./...`。並行処理を変えたら `-race` を付ける。

## 間違えやすい点

- error を捨てない。包む場合は `%w` を使う。
- goroutine には終了条件を持たせる。`context` は第 1 引数で渡す。
- slice は元の配列を共有する。nil の map への書き込みは panic する。
- `defer` は関数の終了まで実行されない。ループ内の確保に注意する。
- 型付きの nil を入れた interface は nil と等しくない。
