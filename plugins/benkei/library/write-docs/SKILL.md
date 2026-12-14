---
name: write-docs
description: リポジトリの構成・運用・データモデル・API の文書や図を作成・更新する。既存の配置と元になるファイルを調べ、必要な文書を選んで検証する。
metadata:
  capability: write
  domain: docs
  technology: any
  phase: any
  visibility: public
---

# ドキュメントを書く

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

提示・投稿・保存する文章は、全文を [文章の規則](../../shared/writing-rules.md) で調べる。

既存の規約と配置を優先する。利用者に影響する変更の文書は、コード・設定・IaC の定義元と同じ PR で更新する。

## Phase 1: 対象を決める

完了条件: 参照した定義元と、更新する文書または新設先が分かっている。

### STEP 1.1: 元になるファイルと利用箇所を探す

`AGENTS.md`・`CLAUDE.md`・既存の索引を読み、製品の種類、構成、環境差を調べる。コード・スキーマ・CLI 定義・CI・IaC など対象の元になるファイルを開き、`rg` で参照する文書を探す。まず既存の該当節を更新し、独立して参照する必要がある場合に文書を新設する。

### STEP 1.2: 配置を決める

| 種別 | 配置例 | 定義元の例 |
| --- | --- | --- |
| 構成 | `architecture/overview.md`、`architecture/<component>/modules.md` | 実行設定、IaC |
| 運用 | `operations/setup.md`、`operations/deploy.md` | 開発コマンドの定義、CI |
| データモデル | `data-model/er.md`、`data-model/tables/<table>.md` | DB スキーマ、移行 |
| API・CLI | `api/<resource>.md`、`api/errors.md` | OpenAPI、ルート・引数定義 |
| 設定 | `configuration/env-vars.md` | 設定定義、環境変数の例 |
| テスト | `testing/running.md`、`testing/isolation.md` | テスト設定 |
| 設計判断。ADR の書き方は write-adr | `adr/<番号>-<slug>.md` | design-*・decide-* の判断 |

既存の配置がなければ `docs/<種別>/` を使い、monorepo では対象パッケージ配下または `docs/<component>/` に分ける。環境別の文書は差分を示し、共通手順にリンクする。

## Phase 2: 書く

完了条件: 文書が元になるファイルと一致し、索引からたどれる。

### STEP 2.1: 必要な情報を書く

- 現在の設計、設定値と理由、実行手順、検証条件を書く。検証結果・更新履歴・設計の経緯は Issue・PR・コミットメッセージなどの記録に残す。複数の部品を拘束する判断と理由は ADR に書く。文書本文では Issue・PR の番号や題名を省き、未決事項は状態が分かるように書く。
- 定義元がある情報は、定義元へのリンクと利用者に必要な補足を書く。画面名・コマンド名・用語は実物と揃える。
- 手順ごとに前提・コマンド・期待結果を示す。複数段階の手順は Phase > STEP を使う。分岐や復旧経路を一覧で追いにくい場合は Phase 3 を使う。
- 構成は [コンポーネントの命名と構成例](../../shared/component-naming.md) に従う。比較では項目名・順序を揃え、共通点は一度だけ示す。該当しない箇所は「なし」、判断できない箇所は「未確定」とする。

### STEP 2.2: 索引を整える

文書を含むフォルダの `README.md` に概要と索引を置く。ファイルを追加・移動・削除したら、索引・リンク元・旧パスの参照を `rg` で探して更新する。

## Phase 3: 図を描く

完了条件: 図が必要な場合、編集元・書き出し結果・参照先が揃い、表示を目視で調べている。

### STEP 3.1: 図を作って書き出す

[図の種類・配置・書き出し](references/diagrams.md) に従って作業する。`check_tools.py drawio` で実行パスを調べ、未導入なら [導入手順](../../shared/setup/README.md#drawio) を参照する。draw.io を導入できない場合は Mermaid で代替し、理由と調べた範囲を報告する。

## Phase 4: 調べる

完了条件: 対象の文書検査が成功し、元になるファイルとの一致・項目の粒度・図の表示を調べている。

### STEP 4.1: 最終文書を検査する

```bash
python3 <skillのディレクトリ>/scripts/check_docs.py docs [--exclude docs/features] [--skip issues readme]
```

利用先の規約が許す検査は `--skip` に `links`・`issues`・`svg`・`readme` を指定して外し、外した項目と理由を報告する。実在する文書フォルダを指定し、除外で対象が抜けていないことを確かめる。検査で出た問題を修正して再実行する。元になるファイルとの一致・項目の粒度・図の表示は、文書を開いて調べる。
