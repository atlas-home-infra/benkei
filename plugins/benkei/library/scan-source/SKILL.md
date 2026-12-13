---
name: scan-source
description: 自分たちが書いたコードをセキュリティスキャンする。secret と SAST の scanner に加え、SQL・コマンドインジェクション、プロンプトインジェクション、認可の欠落などの論理上の問題を読んで調べる。依存は scan-dependency、インフラ定義は scan-infrastructure、公開経路の境界は review-trust-boundary を使う。
metadata:
  capability: review
  domain: security,software,backend
  technology: any
  phase: code,build,release
  visibility: public
---

# ソースコードをセキュリティスキャンする

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

[共通手順](../../shared/scan-core.md)に従い、対応する STEP に以下を加える。

## STEP 1.2: 道具を調べる

| 対象 | scanner |
| --- | --- |
| secret | gitleaks。作業ツリーと履歴を見る |
| SAST | semgrep |

## STEP 2.2: 観点ごとに読む

| 観点 | 探す箇所 | 見ること |
| --- | --- | --- |
| injection | SQL・シェル・パス・テンプレートの組み立て | 外部入力が、検証やエスケープなしに文字列へ入るか |
| prompt injection | LLM に外部の文章を渡す箇所 | LLM の出力が、実行・書き込み・外部送信につながるか。その操作が人の承認なしで動くか |
| 認可 | 権限が要る操作の入口 | 呼び出し元の権限を、操作の直前に検査しているか。ID を変えて他人の資源に届かないか |
| secret の扱い | ログ・エラー・レスポンス・設定の読み込み | 認証情報が出力や保存先に漏れないか |

公開経路やゲートウェイでの認証は review-trust-boundary の担当。ここではコードの中の検査を見る。
