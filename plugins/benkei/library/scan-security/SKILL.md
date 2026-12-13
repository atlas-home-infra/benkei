---
name: scan-security
description: リポジトリ全体をセキュリティスキャンする。secret・依存の既知脆弱性・SAST・IaC とコンテナ設定の scanner を実行し、findings を集めて security-scan-reviewer で判定する。依存の追加・更新の差分は review-dependencies、公開経路は review-trust-boundary を使う。
metadata:
  capability: review
  domain: security,software,infrastructure
  technology: any
  phase: code,build,release
  visibility: public
---

# セキュリティスキャンを実行する

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

scan の実行と findings の判定だけを行う。脆弱性の修正はしない。

```mermaid
flowchart LR
  A[対象を決める] --> B[scanner を実行する]
  B -->|findings| C[security-scan-reviewer が判定する]
  C --> D[報告する]
```

## 判断基準

- プロジェクトに scan のコマンドや設定があれば、それを使う。無いときだけ下の表の scanner を使う。
- scanner の出力は findings であり、脆弱性の確定ではない。判定は security-scan-reviewer に任せる。
- secret が見つかったら、値を報告に書かない。ファイルと行だけを書く。

| 対象 | scanner | 見るもの |
| --- | --- | --- |
| secret | gitleaks | 作業ツリーと履歴の認証情報 |
| 依存 | osv-scanner | ロックファイルの既知脆弱性 |
| SAST | semgrep | コードの危険なパターン |
| IaC・コンテナ設定 | trivy | Terraform・Kubernetes・Dockerfile の設定ミス |

## Phase 1: 対象を決める

完了条件: scan する対象の種類と、使う scanner が決まっている。

### STEP 1.1: 対象の種類を決める

リポジトリの内容から、表の4種類のうち該当するものを選ぶ。依頼で種類が指定されていれば、それに従う。

### STEP 1.2: scanner を調べる

プロジェクトの scan コマンドを AGENTS.md・Makefile・CI 設定で探す。無ければ [setup](../../shared/setup/README.md) の `check_tools.py` で、表の scanner が導入済みか調べる。未導入の scanner は、導入手順を示してユーザーに尋ねる。

## Phase 2: scan を実行する

完了条件: 選んだ種類ごとに、scanner の実行結果が手元にある。

### STEP 2.1: 実行する

scanner を JSON 出力で実行する。出力を作業ツリーの外に置く。リポジトリに scan 結果をコミットしない。

### STEP 2.2: findings に整える

種類・ファイル・行・規則 ID・scanner の重大度を1件1行に整える。同じ箇所の重複は1件にまとめる。

## Phase 3: 判定して報告する

完了条件: findings ごとに判定があり、報告に未実行の種類と未検証の事項が書かれている。

### STEP 3.1: 判定を依頼する

[独立レビュー](../../shared/independent-review.md)の手順で、security-scan-reviewer に findings を渡す。種類ごとに1つ起動してよい。Claude Code では `subagent_type` に `benkei:security-scan-reviewer` を指定する。

### STEP 3.2: 報告する

[重大度の基準](../../shared/review-severity.md)で、重大度順に書く。誤検知は理由を添えて分ける。scan しなかった種類は、理由とともに未実行として書く。
