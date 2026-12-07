---
name: write-release
description: リリースを準備する。前回のリリースからの変更を集め、バージョン（semver 等）を決め、CHANGELOG・リリースノートを書き、バージョンの更新・タグ・GitHub Release の作成を行う。タグの push と Release の公開はユーザーの承認後に行う。
metadata:
  capability: write
  domain: any
  technology: any
  phase: release
  visibility: public
---

# リリースを準備する

## 判断基準

- バージョンはプロジェクトの方式（semver・calver 等）に従う。semver なら、破壊的変更はメジャー、機能追加はマイナー、修正だけならパッチ。1.0 未満の扱いはプロジェクトの規約を確認する。
- リリースノートは利用者に向けて書く。内部のリファクタリングは載せず、破壊的変更と移行手順を先頭に置く。
- リリースが自動化されている（タグ・ワークフロー・release-please 等）なら、その手順に従い、手で同じ操作をしない。

## Phase 1: 変更を集める

完了条件: 前回のリリースからの変更が、利用者への影響ごとに分類されている。

### STEP 1.1: 範囲を決める

最新のリリースタグ（`git describe --tags --abbrev=0`、`gh release list`）から HEAD までのコミットと、マージされた PR を集める。

### STEP 1.2: 分類する

破壊的変更・機能追加・修正・非推奨・セキュリティに分類する。分類できない変更は PR・Issue を読んで判断する。

## Phase 2: バージョンと文書を書く

完了条件: バージョン、CHANGELOG・リリースノートの差分ができている。

### STEP 2.1: バージョンを決めて更新する

バージョンを書くファイル（package.json・pyproject.toml・Cargo.toml・plugin.json 等）をすべて探し、揃えて更新する。

### STEP 2.2: CHANGELOG とリリースノートを書く

既存の CHANGELOG の形式（Keep a Changelog 等）に従う。破壊的変更には移行手順を書く。

## Phase 3: 公開する

完了条件: タグと Release が作成され、成果物が識別できる。

### STEP 3.1: 承認を得る

バージョン、リリースノート、タグを付けるコミットをユーザーに示し、承認を得る。

### STEP 3.2: タグと Release を作る

プロジェクトのリリース手順に従う。手で作る場合は `git tag -a v<version> -m ...`、`git push origin v<version>`、`gh release create v<version> --notes-file <file>`。自動のワークフローが起動した場合は、その結果を確認する。
