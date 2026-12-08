---
name: implement-interface
description: 利用者や他システムとの境界（UI・HTTP API・CLI・ライブラリの公開関数）を実装する。入力の検証、契約（型・スキーマ）、エラーの伝え方、互換性が中心になる変更で使う。契約そのものの設計は design-contract を使う。
metadata:
  capability: implement
  domain: frontend,backend
  technology: any
  phase: code
  visibility: public
---

# 境界を実装する

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を確認する](../../shared/verify-outcome.md)。

[共通手順](../../shared/implement-core.md)に従い、対応する STEP に以下を加える。

## STEP 2.2 に加える判断基準

- 外部からの入力は境界で検証し、内側には検証済みの値だけを渡す。
- 契約（型・スキーマ・OpenAPI・引数定義）は1か所で定義し、実装・テスト・文書はそこから参照する。
- 失敗は利用者が次の行動を取れる形で返す（HTTPステータス・終了コード・画面上のメッセージ）。内部情報は出さない。
- 公開済みの契約を変える場合は、互換の保ち方か移行手順を示す。
- HTTP・gRPC API は、設計で採用した [Google AIP](../../shared/google-aip.md) の項目を契約と照合して実装する。
- UIは読込中・空・エラーの状態を持ち、キーボード操作とラベルを確保する。

## Phase 3 の完了条件に加えること

- 正常・不正入力・権限なしの各ケースを、境界のテスト（APIテスト・CLIの引数テスト・コンポーネントテスト）で確認している。
- HTTP・gRPC API は採用した契約の異常系を確認する。公開済みの契約に影響する場合は、旧クライアントの要求と応答の解釈も確認する。
- UIの変更は verify-changes でブラウザー操作まで確認している。
