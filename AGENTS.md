# Benkei

Claude Code・Codex 向けの DevOps 横断 Agent Toolkit。1 repo が Marketplace と Plugin（`plugins/benkei`）を兼ねる。

## 構成と正本

- `plugins/benkei/library/<skill>/`: skill の正本。編集はここで行う。
- `plugins/benkei/shared/`: 複数 skill が参照する共通文書。
- `plugins/benkei/skills/route-skill/`: 手書きの router。
- `plugins/benkei/skills/<skill>/`（route-skill 以外）と `plugins/benkei/index.json`: 生成物。手で編集しない。
- `benkei.config.json` の `expose`: ネイティブ発見させる skill。

## skill を追加・変更するとき

1. frontmatter に `name`・`description`・`metadata` を書く。語彙は `schemas/vocabulary.json`、複数値はカンマ区切り。
2. 共通文書は `[..](../../shared/<file>.md)` の相対リンクで参照する。Plugin 外（`../../../` 以上）は参照しない。キャッシュへコピーされると切れる。
3. `python3 tools/build.py` を実行し、生成物も一緒にコミットする。
4. `python3 tools/build.py --check` と `python3 tools/release.py version` が通ることを調べる。

## skill の書き方

- 1 skill = 1 作業。目的・使う場面・コマンド・判断基準を書く。
- 手順は `## Phase N` > `### STEP N.M` で構成し、各 Phase に完了条件を置く（`build.py --check` が検査する）。
- プロジェクト固有のコマンド・パス・サービス名と、個人のアカウント・メールアドレス・ホームディレクトリのパスを書かない（後者は `build.py --check` が検出する）。「プロジェクトの検証コマンド（AGENTS.md・Makefile 等で調べる）」のように探し方を書く。パスの例は `/home/<user>/`・`C:\Users\<user>\` のように `<>` のプレースホルダーで書く。エスケープした形（`C:\\Users\\<user>\\`）も同じにする。
- script は skill 内（複数 skill で使うものは `shared/`）に置き、自己位置から相対でパスを解決する。Python 標準ライブラリだけで書き、Windows・macOS・Linux で動かす。
- 境界・方針を決める design-* には、対応する review-*（例: design-trust-boundary と review-trust-boundary）を置く。review は design の境界表と照合する。
- 用語は `plugins/benkei/shared/glossary.md` で 1 語 1 義にする。用語集は利用先にも適用されるので、このリポジトリだけの語は下の「このリポジトリの用語」に置く。多義語は `schemas/banned-terms.json` に追加し、`build.py --check` で検出する。
- 外部ツールを使う skill は、導入手順を `shared/setup/README.md` に OS 別で書き、`check_tools.py` で検出できるようにする。
- 同じ種類の作業で共通する手順は `shared/<種類>-core.md` に置き（例: implement-*、troubleshoot-*、review-*）、各 skill には差分だけを共通手順の STEP 番号に対応させて書く。言語ごとに道具が違う場合は skill を分けず、`references/<言語>.md` に分ける。
- 複数の skill が使う言語ごとの知識は `shared/languages/<言語>.md` に置く。
- 概要の言い換えや、他 skill の規約の複製で分量を増やさない。
- 説明や記述の前に [構造を決める](plugins/benkei/shared/structure-work.md)。各 skill からも参照する。
- 各 skill から [実行結果の検証](plugins/benkei/shared/verify-outcome.md) を参照し、固有の完了条件は各 Phase に書く。

## このリポジトリの用語

| 用語 | 意味 |
| --- | --- |
| リリース | バージョンを上げて、両ランタイムへ配布するまでの一連の作業 |
| リリース PR | バージョンだけを上げる PR。通常の PR はバージョンを据え置く |
| 配布 | `dist/claude`・`dist/codex` へ push すること |
| GitHub の release | 配布の記録。配布ワークフローが、`plugin.json` の version で作る。tag `claude/vX.Y.Z`・`codex/vX.Y.Z` に対応する。「リリース」と書かない |
| 正本 / 生成物 | 「構成と正本」の区分 |

## Git・GitHub

- 作業は `main` から分けたブランチで行い、PR を経由して `main` に取り込む。
- ブランチ: `(feat|fix|docs|refactor|ci|chore)/<issue番号>-<slug>`
- PR 本文は write-pr skill と `.github/pull_request_template.md` に従う。
- ワークフローの action は commit SHA で固定し、行末に版を書く（`actions/checkout@<40 桁の SHA> # v4.4.0`）。tag は書き換えられるため。更新は Dependabot の PR で行う。`build.py --check` が tag の指定を検出する。

### main のブランチ保護

リポジトリの **Settings → Branches** で `main` を保護する。PR 経由のマージと下表の CI チェック成功を必須にし、管理者にも適用する。force push とブランチ削除は禁止する。

| 必須チェック | 対象 |
| --- | --- |
| `check` | 生成物とバージョン |
| `install-claude`、`install-codex` | 両ランタイムのインストール |

OS ごとのスクリプトの検査（`scripts-cross-os`）は、`main` への push 時だけ実行する。失敗すると配布が止まるので、修正 PR で直す。

## リリース

1. 通常の PR は、バージョンを据え置いて `main` にマージする。
2. 変更をまとめて公開するタイミングで、リリース PR を作り、Claude Code と Codex の `plugin.json` の `version` を同じ新しい値に更新する。`python3 tools/release.py version` で一致を調べる。
3. リリース PR をマージする。`main` の CI 成功後、配布済みより新しい版を `deploy-claude.yml`・`deploy-codex.yml` が自動で公開する。
4. `dist/claude` と `dist/codex` それぞれへの push 成功と、GitHub の release（tag `claude/vX.Y.Z`・`codex/vX.Y.Z`）の作成を調べる。そのランタイムのリリースは、push と release の作成で完了する。

### 片方の配布に失敗した場合

1. Actions で、リリース対象の `main` コミットの CI が成功していることを調べる。`Deploy claude` と `Deploy codex` のログで checkout した元コミットを照合し、失敗した側の run ID と原因を特定する。失敗したジョブのログは `gh run view <run-id> --log-failed` で調べられる。
2. 一時的な失敗を解消したら、その配布 run の **Re-run failed jobs** を選ぶ。CLI では `gh run rerun <run-id> --failed` を使い、`gh run watch <run-id> --exit-status` で結果を調べる。元の CI が検証したコミットを再利用する。コミットの修正が必要なら、修正 PR を `main` にマージして CI から配布する。
3. Actions の結果と、`dist/claude`・`dist/codex` の各 `plugin.json` の版を調べる。同版または新版が既に公開済みの場合は再実行が push を省略するため、ログと配布済みの版を照合する。release が無ければ、再実行が release だけを作る。配布先に直接 push しない。

[GitHub Actions の再実行](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs)

## 応答・文章

- 結論と、判断に必要な事実だけを書く。作業の経過を逐一書かない。
- 同じ内容を表と箇条書き、本文とまとめで繰り返さない。
- 検証済みと未検証は区別するが、一文で済ませる。
- Issue・PR・コミットメッセージも同じ。言い換えを避け、本質だけを書く。
- 実装は冗長にしない。使われないコード・先回りの抽象化・保証済みの再検査を書かない。
- GitHub に書く絵文字は `:red_circle:` 等のショートコードにする。Unicode の絵文字は OS によって表示されない（例: Mac で見えて Windows で見えない）。
