---
name: troubleshoot-performance
description: 処理が遅い、メモリ・CPU・ディスク・接続数を使いすぎる、負荷で劣化するなど、性能と資源の問題の原因を計測で特定して直す。プロファイラー・クエリ計画・負荷試験で測ってから最適化し、改善を数値で示す。
metadata:
  capability: troubleshoot
  domain: any
  technology: any
  phase: code,test,operate,monitor
  visibility: public
---

# 性能・資源の問題を調べる

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

[共通手順](../../shared/troubleshoot-core.md)に従い、対応する STEP に以下を加える。

## STEP 1.1: 症状を書き出す

応答時間のパーセンタイル・スループット・メモリ上限の目標と、現状の値を書く。目標がなければユーザーに尋ねる。

## STEP 1.2: 再現する

本番に近いデータ量・環境で複数回計測し、ばらつきを記録する。本番での負荷試験・プロファイリングはユーザーの承認を得てから実施する。

## STEP 2.2: 仮説を検証する

- プロファイラーで時間・メモリを使う箇所を特定する。道具は py-spy・cProfile、Chrome DevTools・`node --prof`、perf・flamegraph、言語のメモリプロファイラーなどから選ぶ。
- データベースは `EXPLAIN` の実行計画と、N+1 を含むクエリの発行回数を見る。
- メモリの増加は、時間をおいた複数のスナップショットの差分で、解放されない参照を探す。

## STEP 3.2: 直す

- 変更はボトルネックに限る。
- 最適化で正しさ・可読性を失う場合は、得られる改善量と比べて判断し、理由を残す。

## Phase 3 の完了条件に加えること

- 同じ条件で測った改善前後の計測値を示せる。
- 回帰を検出できるベンチマークか監視があるか、ない理由を書いている。
