---
name: write-issue
description: GitHubのIssueを作成・更新する。関連コードと文書を調べ、利用先のテンプレート、なければ不具合・調査・検討・検証・機能追加のIssueの種類ごとの構成で本文を書いて投稿する。投稿前の承認は利用先が不要と定める場合を除き得る。Issueの妥当性の評価にはreview-issueを使う。
metadata:
  capability: write
  domain: any
  technology: any
  phase: plan
  visibility: public
---

# Issueを作成・更新する

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

Issue の作成と本文更新だけをする。

[Issue・PR のリポジトリ設定と再実行の手順](../../shared/issue-pr-settings.md)に従う。

## Phase 1: 調査する

完了条件: 採用するリポジトリ設定、書く内容の根拠、担当と配置先、不明点が分かっている。

### STEP 1.1: 対象を読む

更新なら `gh issue view <n>` で現在の本文を読む。トピックに関連するソース・文書を読む。

### STEP 1.2: 不明点を尋ねる

コードとユーザー指示の不明点・矛盾を洗い出し、ユーザーに尋ねて埋める。推測では埋めない。

### STEP 1.3: 責務と配置先を決める

やりたいことを振る舞いに分け、それぞれの担当と配置先を決める。境界の定義がなければ [design-responsibility-boundary](../design-responsibility-boundary/SKILL.md) で調べて推定する。割り当ては assign-responsibilities、配置先は decide-implementation-location に従う。担当が既存の境界に合わない、または複数の部品にまたがる場合は、推測で決めずに調べる。

## Phase 2: 本文を書く

完了条件: テンプレートに沿い、受入条件・完了条件の節がある場合は検証方法つきで書かれている。

### STEP 2.1: テンプレートを選ぶ

[節立ての優先順](../../shared/issue-pr-settings.md)に従い、依頼の種類に合うフォームやテンプレートを選ぶ。更新では既存のタイトルと本文を手がかりにする。適用されるフォームやテンプレートがなければ、種類に合う次の構成を読んで使う。

| 種類 | 使う場面 | 構成 |
| --- | --- | --- |
| 不具合 | 原因が分かっている不具合 | [bug.md](references/bug.md) |
| 調査を伴う不具合 | 原因が分かっていない不具合 | [bug-investigation.md](references/bug-investigation.md) |
| 検討 | 方針を決める | [discussion.md](references/discussion.md) |
| 検証 | 動作や仮説を検証する | [verification.md](references/verification.md) |
| 機能追加 | 上のどれでもない変更 | [feature.md](references/feature.md) |

### STEP 2.2: 書く

- Scope と Out of Scope は、同じ階層の部品で書く。名詞・動詞の形と大きさも揃える。
- 本質だけを書く。同じ内容は 1 つの節にだけ書く。Description と Acceptance Criteria で繰り返さない。背景の一般論や修飾は省く。
- 受入条件は 1 条件を 1 行にし、「誰が・何をしたとき・何が観測できるか」を判定できる語で書く。「適切に」「必要に応じて」のような語は、数値・状態・列挙に置き換える。利用先の規約と既存の Issue の用語を使い、定義がない語は [用語集](../../shared/glossary.md) に従う。
- 受入条件は、対応ブランチの PR をマージした時点で達成を調べられるものだけにする。たとえば実装・テスト・文書の更新。デプロイ後の動作の検証、配布物の検証、運用での観察などマージ後にしか確かめられないものは、受入条件に入れず `## マージ後にする作業` に書く。受入条件と同じ階層の `##` に置き、検証方法と完了の判断基準を添える。
- 矛盾・注意事項は本文に明記する。
- 作業単位の掲載先はリポジトリの規約に従う。既定では Issue コメントに書く。
- GitHub へ投稿する本文の絵文字はショートコードで書く。チャットの提示用表示で重大度を示す場合は [重大度の表記](../../shared/review-severity.md) に従う。

## Phase 3: 投稿する

完了条件: 本文が投稿され、結果を調べている。

### STEP 3.1: 草案を提示する

提示・投稿の前に、全文を [文章の規則](../../shared/writing-rules.md) で調べる。個人情報が含まれないかを review-personal-data で調べる。

[投稿の承認](../../shared/issue-pr-settings.md#投稿の承認)に従う。承認を得る場合、Scope を持つ構成では先に Scope と Out of Scope の責務表だけを提示し、担当と配置先の承認を得てから草案を書く。草案を提示し、修正依頼があれば更新して再提示する。

### STEP 3.2: 投稿する

作成は `gh issue create --title <title> --body-file <file>`、更新は `gh issue edit <n> --body-file <file>` を実行する。必要な設定を適用し、投稿後に番号・URL・本文を調べる。
