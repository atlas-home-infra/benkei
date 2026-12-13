---
name: troubleshoot-build
description: ビルド・CI・依存解決・実行環境のセットアップが失敗するときに、原因を特定して直す。ローカルでは通るのに CI で落ちる、不安定に落ちる flaky なテスト、OS・バージョン差による失敗を含む。コードの誤動作は troubleshoot-bug を使う。
metadata:
  capability: troubleshoot
  domain: any
  technology: any
  phase: build,test
  visibility: public
---

# ビルド・CI の失敗を調べる

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

[共通手順](../../shared/troubleshoot-core.md)に従い、対応する STEP に以下を加える。

## STEP 1.2: 再現する

- CI のログは最初のエラーから読む。後続のエラーは連鎖であることが多い。GitHub Actions は `gh run view <id> --log-failed` で失敗したステップだけを読める。
- flaky なテストは、同じコミットで繰り返し実行して失敗率を測る。

## STEP 2.1: 差分を列挙する

- ローカルと CI の差を列挙し、1 つずつ揃える。差は OS、ランタイムと依存のバージョン、環境変数、秘密情報、キャッシュ、並列度、タイムゾーン、ロケール、改行コード、パスの大文字小文字から探す。
- 依存の問題は、ロックファイルの差分と、ロックファイルを使わずに解決していないかを確かめる。キャッシュを消して再現するかを見る。
- flaky なテストは、順序依存・時刻・乱数・共有状態・外部サービス・タイムアウトを疑う。

## STEP 3.2: 直す

- 原因を直して通す。リトライ・タイムアウト延長・テストのスキップは、原因を残すので使わない。
- CI の設定変更が他のジョブ・ブランチに及ぼす影響を調べる。

## Phase 3 の完了条件に加えること

- 修正後、該当するジョブが成功している。flaky なら、繰り返し実行で失敗しない。
