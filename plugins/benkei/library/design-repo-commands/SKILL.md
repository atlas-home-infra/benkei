---
name: design-repo-commands
description: リポジトリの開発コマンド（セットアップ・検査・リソース操作）の入口を設計する。公開する操作、名前（リソース名:動詞）、引数、標準出力の契約、副作用と冪等性を、Taskfile・Makefile などのツールに依存せず決める。task・make の入口やセットアップコマンドを新しく決める、コマンド名を揃えるときに使う。定義の実装は implement-repo-commands を使う。
metadata:
  capability: design
  domain: software,infrastructure
  technology: any
  phase: plan
  visibility: public
---

# リポジトリの開発コマンドを設計する

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

操作の名前・引数・出力・副作用を決める。Taskfile・Makefile の記述は implement-repo-commands で行う。

## Phase 1: 現状を確かめる

完了条件: 既存の入口、利用者、実行環境が分かっている。

### STEP 1.1: 既存の入口を探す

リポジトリの規約・README・CI と、Taskfile・Makefile・`package.json` の scripts・`pyproject.toml`・既存の CLI を読む。公開済みの名前は維持し、変える場合は利用箇所の移行も設計に含める。

### STEP 1.2: 利用者と操作を洗い出す

操作を呼ぶのが人・CI・エージェントのどれかと、必要な操作（セットアップ、検査、リソースの一覧・更新など）を挙げる。

## Phase 2: 操作を設計する

完了条件: 各操作に、名前・引数・出力・副作用・冪等性が決まっている。

### STEP 2.1: 名前を決める

理想の形は `<resource>:<verb>`。対象を表す名詞と動詞を小文字の kebab-case で書く。[Google AIP の標準操作](../../shared/google-aip.md) を手がかりに、一覧・個別取得・作成・更新・削除には `list`・`get`・`create`・`update`・`delete` を使う。同じリソースには同じ動詞を使う。リポジトリ全体の操作は `repo:setup`・`repo:check` のように目的を表す動詞にする。

ここで決めるのはツールに依存しない論理名。Make の慣習に合わせた綴りへの変換は implement-repo-commands の `references/make.md` で行う。

### STEP 2.2: 引数を決める

同じ操作の絞り込み・件数・出力形式は `--status active`、`--limit 20`、`--format json` のような名前付きオプションにする。操作名は維持し、結果や副作用の意味が変わるときに操作を分ける。許容値と既定値は、処理本体（CLI）で検証し、ヘルプで調べられるようにする。

### STEP 2.3: 出力と終了コードを決める

`--format json` の標準出力には JSON だけを出し、進捗や診断は標準エラー出力に送る。失敗は非 0 の終了コードで表す。

### STEP 2.4: 副作用と冪等性を決める

前提が不足している場合は、副作用の前に失敗させる。再試行されるセットアップや更新は、[冪等性](../../shared/software-principles.md#条件に応じて使う観点) を処理本体で保証する。

## Phase 3: 設計を引き渡す

完了条件: 実装者が追加の判断なしに定義を書ける操作表がある。

### STEP 3.1: 操作表を書く

| 操作 | 引数 | 出力 | 副作用 | 冪等 |
| --- | --- | --- | --- | --- |
| `dataset:list` | `--status`、`--format` | JSON（標準出力） | なし | 自明 |
| `repo:setup` | なし | 診断のみ（標準エラー出力） | 依存をインストール | 冪等 |

既存の入口との対応と、移行が要る名前があれば併記する。

複数の部品を拘束する判断は write-adr で記録する。
