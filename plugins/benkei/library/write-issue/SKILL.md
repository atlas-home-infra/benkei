---
name: write-issue
description: GitHubのIssueを作成・更新する。関連コードと文書を調べ、リポジトリのIssueテンプレートに沿った本文（目的・設計・受入条件）を書き、ユーザーの承認後に投稿する。Issueの妥当性の評価にはreview-issueを使う。
metadata:
  capability: write
  domain: any
  technology: any
  phase: plan
  visibility: public
---

# Issueを作成・更新する

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を確認する](../../shared/verify-outcome.md)。

Issue の作成・本文更新だけを行う。コードの実装・テスト・ビルドは行わない。

[Issue・PR のリポジトリ設定と再実行の手順](../../shared/issue-pr-settings.md)に従う。

## Phase 1: 調査する

完了条件: 採用するリポジトリ設定、書く内容の根拠、不明点が分かっている。

### STEP 1.1: 対象を読む

更新なら `gh issue view <n>` で現在の本文を読む。トピックに関連するソース・文書を読む。

### STEP 1.2: 不明点を確認する

コードとユーザー指示の不明点・矛盾を洗い出し、ユーザーに確認する。推測で埋めない。

## Phase 2: 本文を書く

完了条件: テンプレートに沿い、受入条件が検証方法つきで書かれている。

### STEP 2.1: テンプレートを選ぶ

`.github/ISSUE_TEMPLATE/` から種類（Feature・Bug・Refactor 等）に合うものを選ぶ。更新ではタイトルの `[<種類>]` を手がかりにする。適用されるフォームやテンプレートがなければ次の構成を使う。

```markdown
## Description
## Design
## Acceptance Criteria
| # | 期待する振る舞い | 検証方法（自動テスト / 手動） |
|---|---|---|
| AC1 | | |
```

### STEP 2.2: 書く

- 本質だけを書く。同じ内容を節をまたいで言い換えない（Description と Acceptance Criteria で繰り返さない）。背景の一般論や修飾を書かない。
- 矛盾・注意事項は本文に明記する。
- 作業タスクの掲載先はリポジトリの規約に従う。既定では Issue コメントに書く。
- GitHub へ投稿する本文の絵文字はショートコードで書く。チャットの確認用表示で重大度を示す場合は [重大度の表記](../../shared/review-severity.md) に従う。

## Phase 3: 承認を得て投稿する

完了条件: 承認した内容が投稿され、結果を確認している。

### STEP 3.1: 草案を提示する

草案をユーザーに提示し、承認を得る。修正依頼があれば更新して再提示する。

### STEP 3.2: 投稿する

作成は `gh issue create --title <title> --body-file <file>`、更新は `gh issue edit <n> --body-file <file>`。必要な設定を適用し、投稿後に番号・URL・本文を確認する。
