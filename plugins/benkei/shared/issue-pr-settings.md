# Issue・PR のリポジトリ設定に従う

利用先である作業対象のリポジトリの規約と skill は、benkei の既定より優先する。

作成・更新する前に、対象リポジトリの規約、`CONTRIBUTING.md`、テンプレートと直近の同種の投稿を調べる。タイトル、必須項目、ラベル、担当、レビュアー、対象ブランチなどは、該当するリポジトリ設定に従う。更新時は対象番号と現在の内容を調べ、既存の形式と指定範囲外の項目を維持する。

本文の節立ては、次の順で最初に見つかったものを使う。

1. 利用先の skill が持つテンプレート。ランタイムの skill 一覧と、利用先の skill の置き場を調べる。置き場は、Claude Code が `.claude/skills/`、Codex が `.agents/skills/` である。
2. リポジトリのテンプレート
3. 組織やアカウントの既定設定
4. 各 skill の既定構成

- Issue は `.github/ISSUE_TEMPLATE/` の選択肢、フォームの必須項目、`config.yml` の受付条件を調べる。単一の `ISSUE_TEMPLATE.md` が適用される場合はその形式を使う。PR は `.github/`・ルート・`docs/` のテンプレートと、種類別の `PULL_REQUEST_TEMPLATE/` を調べる。
- GitHub でリポジトリ固有の定義がなければ、組織やアカウントの既定設定を調べる。[GitHub の既定設定](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file)

## 投稿の承認

投稿の前に本文を提示し、ユーザーの承認を得る。利用先の規約か skill が「依頼が投稿の許可を兼ねる」と明記している場合だけ、投稿前の承認を待たずに投稿する。

## 重複の防止と投稿後の検証

作成前に、同じ依頼に対応する既存の Issue や同じ head・base の PR を探す。一致する対象があれば番号を確定して更新し、目的の状態であればその結果を返す。本文更新やコメントの再実行時も、同じ内容が反映済みかを調べる。投稿結果が不明なときは、対象と反映結果を照合してから再試行を判断し、重複の有無を調べられなければ未検証として報告する。投稿後は番号・URL・反映内容を調べる。
