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
4. `python3 tools/build.py --check` と `python3 tools/release.py version` が通ることを確認する。

## skill の書き方

- 1 skill = 1 タスク。目的・使う場面・コマンド・判断基準を書く。
- 手順は `## Phase N` > `### STEP N.M` で構成し、各 Phase に完了条件を置く（`build.py --check` が検査する）。
- プロジェクト固有のコマンド・パス・サービス名と、個人のアカウント・メールアドレス・ホームディレクトリのパスを書かない（後者は `build.py --check` が検出する）。「プロジェクトの検証コマンド（AGENTS.md・Makefile 等で確認）」のように探し方を書く。
- script は skill 内（複数 skill で使うものは `shared/`）に置き、自己位置から相対でパスを解決する。Python 標準ライブラリだけで書き、Windows・macOS・Linux で動かす。
- 外部ツールを使う skill は、導入手順を `shared/setup/README.md` に OS 別で書き、`check_tools.py` で検出できるようにする。
- 同じ種類の作業で共通する手順は `shared/<種類>-core.md` に置き（例: implement-*、troubleshoot-*、review-*）、各 skill には差分だけを共通手順の STEP 番号に対応させて書く。言語ごとに道具が違う場合は skill を分けず、`references/<言語>.md` に分ける。
- 概要の言い換えや、他 skill の規約の複製で分量を増やさない。

## Git・GitHub

- 作業は `main` から分けたブランチで行い、PR を経由して `main` に取り込む。
- ブランチ: `(feat|fix|docs|refactor|ci|chore)/<issue番号>-<slug>`
- PR 本文は write-pr skill と `.github/pull_request_template.md` に従う。

## リリース

1. 通常の PR は、バージョンを据え置いて `main` にマージする。
2. 変更をまとめて公開するタイミングで、リリース PR を作り、Claude Code と Codex の `plugin.json` の `version` を同じ新しい値に更新する。`python3 tools/release.py version` で一致を確認する。
3. リリース PR をマージする。`main` の CI 成功後、配布済みより新しい版を `deploy-claude.yml`・`deploy-codex.yml` が自動で公開する。
4. `dist/claude` と `dist/codex` それぞれへの push 成功を確認する。そのランタイムのリリースは push 成功で完了する。

## 応答・文章

- 結論と、判断に必要な事実だけを書く。作業の経過を逐一書かない。
- 同じ内容を表と箇条書き、本文とまとめで繰り返さない。
- 確認済みと未確認は区別するが、一文で済ませる。
- Issue・PR・コミットメッセージも同じ。言い換えを避け、本質だけを書く。
- 実装は冗長にしない。使われないコード・先回りの抽象化・保証済みの再検査を書かない。
- GitHub に書く絵文字は `:red_circle:` 等のショートコードにする。Unicode の絵文字は OS によって表示されない（例: Mac で見えて Windows で見えない）。
