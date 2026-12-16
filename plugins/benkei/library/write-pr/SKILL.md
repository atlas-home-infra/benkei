---
name: write-pr
description: PR 本文を作成・更新する。対象リポジトリの設定・テンプレートに沿って、実際の差分と検証結果を記載する。
metadata:
  capability: write
  domain: any
  technology: any
  phase: code,release
  visibility: public
---

# PR 本文を書く

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

[Issue・PR のリポジトリ設定と再実行の手順](../../shared/issue-pr-settings.md)に従い、PR 本文はマージ時点で正しい現在の状態を書く。適用されるテンプレートがなければ、見出しを `# 概要` → `# 影響範囲` → `# 実装` → `# おこなった検証` → `# その他` の順にする。`# 実装` の配下は `## ACとの対応` → `## 変更内容（ダイジェスト）` の順にする。

## Phase 1: 事実を集める

完了条件: 採用するリポジトリ設定と、差分・CI・関連 Issue・検証結果を把握している。

### STEP 1.1: 根拠を集める

- リポジトリ直下で `python3 <skillのディレクトリ>/scripts/pr_facts.py [base]` を実行し、コミット、差分、CI を調べる。 [git・gh の導入](../../shared/setup/README.md)
- 関連 Issue の受入条件を読み、対象のテンプレートと直近の同種 PR を確かめる。リポジトリの検証コマンドを実行し、実測値を控える。

## Phase 2: 本文を書く

完了条件: 対象テンプレートに沿った本文があり、差分・受入条件・検証結果を照合できる。

### STEP 2.1: 目的・変更・根拠を書く

- 目的と影響範囲を示す。関連 Issue があり、完了する場合は `Closes #n`、未達の条件が残る場合は `Refs #n` と残作業を書く。既定では調べてほしい点を3点以内に絞る。
- 変更を対応するコミットと結び付ける。受入条件の実装箇所は、最終 HEAD の固定リンクと実測した行番号で示す。
- 実行した検証と結果を書き、未実施には理由を添える。必要な署名を末尾に付ける。

### STEP 2.2: 投稿前に照合する

全文を [文章の規則](../../shared/writing-rules.md) で調べる。個人情報が含まれないかを review-personal-data で調べる。採用したテンプレート、必須項目、リンクの SHA・行番号、検証結果、Issue の関連付け、投稿設定を現在の対象と照合する。履歴の掲載先はリポジトリの規約に従う。

## Phase 3: 投稿する

完了条件: 対象 PR に本文と必要な設定が反映され、必要な履歴が規約に沿って記録されている。

### STEP 3.1: 承認を得る

[投稿の承認](../../shared/issue-pr-settings.md#投稿の承認)に従う。

### STEP 3.2: 作成・更新する

- 作成: `gh pr create --base <base> --title "<title>" --body-file <file>`
- 更新: HEAD の SHA・行番号・件数・検証結果を取り直して本文に反映し、`gh pr edit <n> --body-file <file>`

### STEP 3.3: 履歴をコメントに残す

レビュー対応、方針・範囲の変更、検証結果の変化は、リポジトリの規約に沿って記録する。コメントに残す場合は、同じ履歴が既に記録されているか調べてから `gh pr comment <n> --body-file <file>` を使う。
