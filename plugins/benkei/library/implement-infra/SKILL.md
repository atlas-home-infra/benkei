---
name: implement-infra
description: IaC（Terraform・Ansible等）、コンテナ、CI/CD、実行環境の設定を実装する。宣言した状態と実環境の差分を扱う変更で使う。CI/CD パイプラインの設計は design-ci-cd を使う。
metadata:
  capability: implement
  domain: infrastructure
  technology: any
  phase: code
  visibility: public
---

# インフラを実装する

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を確認する](../../shared/verify-outcome.md)。

[共通手順](../../shared/implement-core.md)に従い、対応する STEP に以下を加える。

## STEP 1.2 に加えること

CI/CD パイプラインの起動条件・検証ゲート・配布先・復旧方針が決まっていなければ、design-ci-cd で設計する。

## STEP 2.2 に加える判断基準

- 宣言的に書き、何度適用しても同じ状態になるようにする。手作業の手順を残さない。
- 適用前に差分（`terraform plan`・`ansible --check --diff`・dry-run）を確認する。適用はユーザーの承認後に行う。
- 秘密値はコード・state・ログに残さず、秘密情報の管理機構から実行時に渡す。
- 権限と公開範囲は最小にし、削除・置換が起きる変更は事前に示す。
- 戻し方（前のバージョンへの戻し・state の復旧）を説明できる。

## Phase 3 の完了条件に加えること

- フォーマット・検証（`terraform fmt -check`・`validate`・lint等）が通り、差分の内容が意図と一致している。
- 適用した場合は結果を、適用していない場合はその旨を報告している。
