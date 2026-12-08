# Issue・PR のリポジトリ設定に従う

作成・更新する前に、対象リポジトリの規約、`CONTRIBUTING.md`、テンプレートと直近の同種の投稿を確認する。タイトル、必須項目、ラベル、担当、レビュアー、対象ブランチなどは、該当するリポジトリ設定に従う。更新時は対象番号と現在の内容を確認し、既存の形式と指定範囲外の項目を維持する。

- Issue は `.github/ISSUE_TEMPLATE/` の選択肢、フォームの必須項目、`config.yml` の受付条件を確認する。単一の `ISSUE_TEMPLATE.md` が適用される場合はその形式を使う。PR は `.github/`・ルート・`docs/` のテンプレートと、種類別の `PULL_REQUEST_TEMPLATE/` を確認する。
- GitHub でリポジトリ固有の定義がなければ、組織やアカウントの既定設定を確認する。適用される定義がなければ各 skill の既定構成を使う。 [GitHub の既定設定](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file)

作成前に、同じ依頼に対応する既存の Issue や同じ head・base の PR を探す。一致する対象があれば番号を確定して更新し、目的の状態であればその結果を返す。本文更新やコメントの再実行時も、同じ内容が反映済みかを確認する。投稿結果が不明なときは、対象と反映結果を照合してから再試行を判断し、重複の有無を確認できなければ確認待ちとして報告する。投稿後は番号・URL・反映内容を確認する。
