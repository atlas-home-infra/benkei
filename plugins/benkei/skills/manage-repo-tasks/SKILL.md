---
name: manage-repo-tasks
description: Go Task（Taskfile）でリポジトリのセットアップやリソース操作を定義・実行する。操作名をリソース名:動詞に揃え、Python は uv run と cli.py、TypeScript は pnpm scripts から呼び出す。
metadata:
  capability: implement, operate
  phase: code, build, operate
  domain: software, infrastructure
  technology: go-task, python, typescript
  visibility: public
---

# リポジトリの操作を Go Task に揃える

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を確認する](../../shared/verify-outcome.md)。

## Phase 1: 操作の入口を確認する

完了条件: 対象リソース、操作、実行環境と既存の入口が分かっている。

### STEP 1.1: 既存の定義を探す

リポジトリの規約・README・CI と、Taskfile およびその include を確認する。Python は `pyproject.toml`・`uv.lock`・既存の CLI、TypeScript は `package.json` の scripts・`packageManager`・ロックファイルを確認する。既存の入口を優先し、公開済みの操作名を変える場合は利用箇所の移行も扱う。

使用するツールがなければ [OS 別の導入手順](../../shared/setup/README.md#task) を参照する。`task --version` で Go Task が使えることを確かめる。

## Phase 2: リソースと操作で名前を揃える

完了条件: 各操作を見つけられ、実装を既存の入口から呼べる。

### STEP 2.1: 操作名を決める

新しい公開タスクは `<resource>:<do>` とし、対象を表す名詞と動詞を小文字の kebab-case で書く。[Google AIP の標準操作](../../shared/google-aip.md) を手がかりに、一覧・個別取得・作成・更新・削除には `list`・`get`・`create`・`update`・`delete` を使う。同じリソースには同じ名前を使う。セットアップや検査には `repo:setup` や `repo:check` のように目的を表す動詞を使う。

### STEP 2.2: 操作のバリエーションをオプションにする

同じ操作の絞り込み、件数、出力形式などは `--status active`、`--limit 20`、`--format json` のような名前付きオプションで表す。`dataset:list` のような操作名を維持し、結果や副作用の意味が変わるときに操作を分ける。オプションの既定値と使い方は CLI の `--help` やタスクの説明で確認できるようにする。

### STEP 2.3: 実装への入口を定義する

公開タスクに `desc` を付ける。Taskfile に依存関係と実行順序を書き、引数の検証や処理本体は既存の CLI やスクリプトで共有する。順番が必要な処理は `cmds` に並べる。前提が不足している場合は、副作用の前に失敗させる。再試行されるセットアップや更新の [冪等性](../../shared/software-principles.md#条件に応じて使う観点) は、Taskfile が呼ぶ処理で保証する。

| 操作 | 新規に定義する場合の入口 |
| --- | --- |
| セットアップ | `task repo:setup`。Python が uv 管理なら `uv sync --locked`、TypeScript が pnpm 管理なら `pnpm install --frozen-lockfile` で、コミット済みのロックファイルを使う。 |
| Python のリソース操作 | `task dataset:list` から `uv run cli.py dataset:list` を呼ぶ。既存の CLI があれば、そのサブコマンドに接続する。 |
| TypeScript のリソース操作 | `task dataset:list` から `pnpm run --silent dataset:list` を呼ぶ。`package.json` の script でプロジェクトの TypeScript 実行方法を使う。 |

CLI にオプションを渡す場合は、Taskfile のコマンド末尾に `{{.CLI_ARGS}}` を置き、`task dataset:list -- --format json` のように呼ぶ。許容値や組み合わせの検証は CLI 側で行う。

`--format json` の標準出力には JSON だけを出し、進捗や診断は標準エラー出力に送る。Taskfile から実行し、標準出力全体を JSON としてパースできることを確かめる。

Taskfile を導入しないリポジトリでは、既存の言語側 CLI や package scripts を直接使う。同じ論理操作には同じ名前を使い、既存のパッケージマネージャーの変更は移行が依頼された場合に扱う。

## Phase 3: 操作を実行して結果を確認する

完了条件: 公開タスクを発見でき、依頼された操作の結果と検証範囲が分かっている。

### STEP 3.1: 実行対象と結果を確かめる

- 対象リポジトリで `task --list` を実行し、公開タスクと説明を確認する。定義と include から入力・対象環境・変更範囲を確認する。
- 定義を追加・変更した場合は、`task --dry <resource>:<do>` で展開を確認し、ローカル環境やテストデータで、既定値と代表的なオプションを実行する。セットアップや再試行される更新は、同じ入力で再実行して依存やリソースが重複しないことも確かめる。
- 操作を依頼された場合は、対象と引数を確定して対応する入口を実行する。更新後は `get`・`list` などで状態を確認する。途中で失敗した場合は、再実行する前に適用済みの変更を確認する。

[Go Task CLI リファレンス](https://taskfile.dev/docs/reference/cli)
