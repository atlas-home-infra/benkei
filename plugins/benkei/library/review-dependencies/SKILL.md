---
name: review-dependencies
description: 依存ライブラリ・ツール・ベースイメージ・GitHub Actions 等の追加や更新をレビューする。必要性、保守状況、ライセンス、既知の脆弱性、バージョン固定とロックファイル、破壊的変更の影響を評価する。差分の一般的なレビューは review-changes、すでに取り込んでいる依存の既知脆弱性の scan は scan-dependency を使う。
metadata:
  capability: review
  domain: security,software,infrastructure
  technology: any
  phase: code,build,release
  visibility: public
---

# 依存の追加・更新をレビューする

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

## 判断基準

- 追加は、既存の依存や標準ライブラリで足りない理由があるときだけ認める。
- 実行時に取り込まれるものは、バージョンを固定し、ロックファイルか、ダイジェスト・コミット SHA を差分に含める。
- 更新は、変更履歴で破壊的変更と自分たちの使い方への影響を確かめる。
- 脆弱性は「該当する機能を使っているか」で影響を判断し、重大度は、件数ではなく機能の使用有無と影響で決める。

## Phase 1: 変更を洗い出す

完了条件: 追加・更新・削除された依存と、直接か推移的かの経路が一覧になっている。

### STEP 1.1: マニフェストとロックファイルの差分を読む

package.json・pyproject.toml・Cargo.toml・go.mod・Dockerfile の `FROM`・`.github/workflows/*.yml` の `uses:`・IaC のプロバイダー/モジュール等の差分を読み、ロックファイルの差分と対応しているか確かめる。

### STEP 1.2: 推移的な変化を見る

ロックファイルで新たに入る推移的依存と、大きく上がるバージョンを調べる。

## Phase 2: 評価する

完了条件: 依存ごとに、必要性・信頼性・影響の評価がある。

### STEP 2.1: 信頼性を確かめる

保守状況として最終リリースとメンテナー、配布元として公式レジストリと名前の取り違え、ライセンスとプロジェクトの方針の適合を調べる。

### STEP 2.2: 脆弱性と固定を確かめる

プロジェクトの監査コマンドがあれば使う。`npm audit`、`pip-audit`、`cargo audit`、`osv-scanner` が例である。GitHub Actions はタグではなくコミット SHA で固定されているか、コンテナはダイジェストで固定されているかを見る。固定の方法はプロジェクトの方針に従う。

### STEP 2.3: 更新の影響を確かめる

変更履歴・移行ガイドの破壊的変更を、実際の呼び出し箇所と突き合わせる。テスト・ビルドの結果を調べる。

## Phase 3: 報告する

完了条件: 依存ごとの判定と、必要な対応が示されている。

### STEP 3.1: 指摘を書く

[共通の基準](../../shared/review-severity.md)で書く。標準機能、既存依存、より小さい依存の代替案があれば示す。

### STEP 3.2: 判定する

review-changes と同じ基準で判定する。
