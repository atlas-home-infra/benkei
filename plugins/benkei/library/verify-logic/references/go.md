# Go

道具は `go install` で入れ、版を `go.mod` の tool ディレクティブか CI の設定で固定する。

| 種類 | 道具 | 実行例 |
| --- | --- | --- |
| 型・静的検査 | go vet・staticcheck | `go vet ./...` / `staticcheck ./...` |
| 性質ベース | rapid | `go test` から実行 |
| ミューテーション | Gremlins | `gremlins unleash` |
| カバレッジ | go test | `go test -coverprofile=cover.out ./...` の後 `go tool cover -func=cover.out` |
| ファジング。任意 | go test | `go test -fuzz=<FuzzName>` |

## 差分だけに実行する

`gremlins unleash --diff <base>` で、ブランチが変更したコードだけに絞る。0.9.0 以降で使える。

## 注意

- go test のカバレッジは文単位で、分岐単位ではない。条件式の分岐は分岐表と照合して確かめる。
