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

## STEP 1.2: 道具を決める

`run_scan.py dependency` が osv-scanner を実行する。

- osv-scanner は、パッケージ名と版を OSV の API へ送る。社内のパッケージ名を送りたくないときは、`--offline` を付ける。このときは脆弱性のデータベースを言語ごとに丸ごと取得して手元で照合し、ロックファイルにない推移的依存は調べない。
- 同じ脆弱性の別名（CVE・GHSA・PYSEC）は 1 件にまとめる。`fixed` には系列ごとの修正版がすべて入るので、判定 agent が今の版の系列に合うものを選ぶ。
- ロックファイルがないときは「未実行」になる。マニフェストの直接依存は、判定 agent が読む。

## STEP 2.2: 観点ごとに読む

この層に、調査 agent が読む観点はない。起動しない。

## STEP 3.1: 判定を依頼する

次の観点は、判定 agent が検出結果ごとに調べる。「見ること」に入れる。

| 観点 | 見ること |
| --- | --- |
| 到達可能性 | 脆弱性の対象の機能を、コードが呼んでいるか |
| 経路 | 直接依存か推移的依存か。上げる先の版があるか |
| 実行時か開発時か | 本番に入る依存か、開発時だけの依存か |

依存の追加・更新の差分は review-dependencies が担当する。ここでは、すでに取り込んでいる依存の既知脆弱性だけを見る。
