---
name: troubleshoot-bug
description: プログラムが誤った結果を返す、例外・クラッシュ・ハングする、データが壊れるなど、コードの誤動作の原因を特定して直す。失敗するテストで再現し、根本原因を直して回帰テストを残す。ビルド・CI の失敗は troubleshoot-build、遅さ・資源の問題は troubleshoot-performance、本番障害の初動は respond-incident を使う。
metadata:
  capability: troubleshoot
  domain: software,simulation
  technology: any
  phase: code,test
  visibility: public
---

# 誤動作の原因を調べる

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

[共通手順](../../shared/troubleshoot-core.md)に従い、対応する STEP に以下を加える。

## STEP 1.2: 再現する

- 失敗する自動テストとして再現する。
- 数値計算・シミュレーションは、既知解のある小さな入力・粗い格子・短い時間で再現する。

## STEP 2.2: 仮説を検証する

- スタックトレースは、自分たちのコードで最初に現れる行から読む。
- 入力から出力までの経路で、値が期待と食い違い始める地点を二分探索する（ログ・デバッガー・アサーション）。
- 境界値・空・null・並行実行・タイムゾーン・文字コード・浮動小数点の誤差・キャッシュの古さを疑う。

## STEP 3.2: 直す

- 同じ原因の誤りが他の箇所にもないか検索する。
- 調査用に入れたログ・デバッグコードは、残す理由がなければ消す。

## Phase 3 の完了条件に加えること

- 再現テストが修正前に失敗し、修正後に通る。
- プロジェクトの既存テストが通る。
