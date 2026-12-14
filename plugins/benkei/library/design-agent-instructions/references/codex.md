# Codex の置き場

公式文書 [Custom instructions with AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) に基づく。2026-12 に参照した。実機での読み込みは検証していない。

| 置き場 | 仕組み | 読み込まれる時点 |
| --- | --- | --- |
| 毎回読む規約（個人） | `~/.codex/AGENTS.override.md`、なければ `AGENTS.md`。場所は `CODEX_HOME` で変更する | 起動時 |
| 毎回読む規約 | プロジェクトルートの `AGENTS.md` | 起動時 |
| 対象のパスの規約 | 下位ディレクトリの `AGENTS.md` | そのディレクトリ以下で起動したとき |

- ルートから作業ディレクトリまでの各階層で、`AGENTS.override.md`、`AGENTS.md`、`project_doc_fallback_filenames` の順に 1 ファイルを読み、ルート側から連結する。
- 合計が既定 32 KiB の `project_doc_max_bytes` に達すると、それ以降は読まれない。
- glob で対象のパスを指定する仕組みと、`@path` の取り込みは、公式文書に記載がない。使えると仮定しない。
- 未検証: ルートで起動したセッションが、作業中に下位の `AGENTS.md` を自分で読むか。確実に読ませる場合は、ルートの `AGENTS.md` に「`<パス>` を変更する前に `<ファイル>` を読む」の表を置く。

検証: 対象のディレクトリで `codex --ask-for-approval never "List the instruction sources you loaded."` を実行する。回答はモデルの自己申告なので、必要なら `codex -c log_dir=./.codex-log` の `codex-tui.log` で調べる。ログはコミット対象外にする。
