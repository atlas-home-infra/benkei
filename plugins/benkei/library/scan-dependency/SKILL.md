---
name: scan-dependency
description: 取り込んでいる依存のセキュリティスキャン。ロックファイルの既知脆弱性を scanner で調べ、脆弱な機能を実際に使っているかを読んで判定する。依存の追加・更新の差分は review-dependencies、自分たちのコードは scan-source を使う。
metadata:
  capability: review
  domain: security,software
  technology: any
  phase: code,build,release
  visibility: public
---

# 依存をセキュリティスキャンする

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

[共通手順](../../shared/scan-core.md)に従い、対応する STEP に以下を加える。

## STEP 1.2: 道具を調べる

osv-scanner を使う。ロックファイルを対象にする。ロックファイルが無い依存は、scanner を「未実行」とし、マニフェストの直接依存を観点ごとに読む。

## STEP 2.2: 観点ごとに読む

| 観点 | 見ること |
| --- | --- |
| 到達可能性 | 脆弱性の対象の機能を、コードが呼んでいるか |
| 経路 | 直接依存か推移的依存か。上げる先のバージョンがあるか |
| 実行時か開発時か | 本番に入る依存か、開発時だけの依存か |
