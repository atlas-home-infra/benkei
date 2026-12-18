---
name: scan-infrastructure
description: インフラの定義（Terraform・Kubernetes・Dockerfile・クラウド設定ファイル）をセキュリティスキャンする。設定ミスを scanner で調べ、公開範囲・権限・暗号化を読んで判定する。動いている環境の検査は対象にしない。信頼境界は review-trust-boundary、自分たちのコードは scan-source を使う。
metadata:
  capability: review
  domain: security,infrastructure
  technology: any
  phase: code,build,deploy
  visibility: public
---

# インフラ定義をセキュリティスキャンする

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

[共通手順](../../shared/scan-core.md)に従い、対応する STEP に以下を加える。

## STEP 1.2: 道具を決める

`run_scan.py infrastructure` が trivy の `config` を実行する。インフラの設定ファイルがないときは「未実行」になる。

## STEP 2.2: 観点ごとに読む

次の観点は、すべて調査 agent が読む。

| 観点 | 探す箇所 | 見ること |
| --- | --- | --- |
| 公開範囲 | ネットワーク・バケット・ポートの定義 | 全体に開いた入口（0.0.0.0/0、公開バケット、公開ポート）があるか。意図した公開か |
| 権限 | 権限・ロール・コンテナの定義 | ワイルドカードの権限、特権コンテナ、root 実行がないか |
| 暗号化と秘匿 | 保存先・通信・環境変数の定義 | 保存時・通信時の暗号化が無効でないか。定義に secret が直書きされていないか |

ここで見るのは、定義ファイルの設定値だけ。経路全体の到達性と認証の評価は review-trust-boundary が担当する。
