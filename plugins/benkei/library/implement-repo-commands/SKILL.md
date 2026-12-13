---
name: implement-repo-commands
description: リポジトリのセットアップ・検査・リソース操作の開発コマンドの入口を、Go Task の Taskfile または Makefile で実装・実行する。設計済みの操作名をツールの記法に直し、Python は uv run と cli.py、TypeScript は pnpm scripts から呼び出す。task・make の定義を追加・変更するとき、定義済みの操作を実行するときに使う。操作の設計は design-repo-commands を使う。
metadata:
  capability: implement, operate
  domain: software,infrastructure
  technology: go-task,make,python,typescript
  phase: code,build,operate
  visibility: public
---

# リポジトリの開発コマンドを実装する

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

[共通手順](../../shared/implement-core.md)に従い、対応する STEP に以下を加える。

## STEP 1.1 に加える: ツールを決める

既存の Taskfile・Makefile・`package.json` の scripts・CLI を読み、既存の入口を優先する。使うツールはリポジトリが既に使うものに従い、どちらもなければ依頼に従う。決まらなければ調べる。

| ツール | 記法 | 導入の検証 |
| --- | --- | --- |
| Go Task | [references/task.md](references/task.md) | `task --version`。[導入手順](../../shared/setup/README.md#task) |
| Make | [references/make.md](references/make.md) | `make --version`。[導入手順](../../shared/setup/README.md#make) |

Python は `pyproject.toml`・`uv.lock`、TypeScript は `package.json` の scripts・`packageManager`・ロックファイルも調べる。

## STEP 1.2 に加える: 操作を設計する

操作の名前・引数・出力・冪等性が決まっていなければ、design-repo-commands で決める。公開済みの名前を変える場合は、利用箇所の移行も扱う。

## STEP 2.2 に加える: 入口を定義する

- 定義には、説明・依存関係・実行順序だけを書く。引数の検証や処理本体は既存の CLI やスクリプトで共有する。
- `dataset:list` のような設計の論理名は、各ツールの記法に変換する。

| 操作 | 新規に定義する場合の入口 |
| --- | --- |
| セットアップ | Python が uv 管理なら `uv sync --locked`、TypeScript が pnpm 管理なら `pnpm install --frozen-lockfile` で、コミット済みのロックファイルを使う。 |
| Python のリソース操作 | `uv run cli.py dataset:list` を呼ぶ。既存の CLI があれば、そのサブコマンドに接続する。 |
| TypeScript のリソース操作 | `pnpm run --silent dataset:list` を呼ぶ。`package.json` の script でプロジェクトの TypeScript 実行方法を使う。 |

- Taskfile・Makefile を導入しないリポジトリでは、既存の言語側 CLI や package scripts を直接使う。既存のパッケージマネージャーの変更は移行が依頼された場合に扱う。

## Phase 3 の完了条件に加えること

- 定義した操作を一覧から発見でき、dry run による展開を調べている。
- 既定値と代表的なオプションで実行し、`--format json` は標準出力全体を JSON としてパースできることを確かめている。
- セットアップや再試行される更新は、同じ入力で再実行してインストールした依存や作成したデータが重複しないことを確かめている。
- 操作の実行を依頼された場合は、対象と引数を確定して実行し、更新後は `get`・`list` などで状態を調べている。途中で失敗したら、再実行する前に適用済みの変更を調べる。
