# Go Task の記法

- 公開する操作の名前は、設計の論理名 `<resource>:<verb>`をそのまま使う。たとえば `dataset:list`。
- 公開する操作に `desc` を付ける。順番が必要な処理は `cmds` に並べ、依存は `deps` に書く。
- CLI にオプションを渡す場合は、コマンド末尾に `{{.CLI_ARGS}}` を置き、`task dataset:list -- --format json` のように呼ぶ。
- 一覧は `task --list`、展開の検証は `task --dry <name>`。

[Go Task CLI リファレンス](https://taskfile.dev/docs/reference/cli)
