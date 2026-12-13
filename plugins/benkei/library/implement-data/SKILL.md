---
name: implement-data
description: データベーススキーマ、マイグレーション、ETL・変換・取込のデータパイプラインを実装する。永続データの形や流れを変える変更で使う。
metadata:
  capability: implement
  domain: data
  technology: any
  phase: code
  visibility: public
---

# データを実装する

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

[共通手順](../../shared/implement-core.md)に従い、対応する STEP に以下を加える。

## STEP 2.2 に加える判断基準

- NOT NULL・一意・外部キー・CHECK の制約は、できる限り DB 側に持たせる。
- マイグレーションは既存データを前提に書き、ロックや長時間処理の影響を見積もる。戻し方を用意する。
- パイプラインは再実行しても結果が重複しないようにし、入力の検証と失敗時の扱いを決める。
- スキーマの定義元（ORM モデルか SQL）を 1 つにし、文書は定義元を参照する。

## Phase 3 の完了条件に加えること

- 空のDBと既存データのあるDBの両方でマイグレーションを適用し、必要なら戻せることを調べている。
- パイプラインは件数・欠損・重複の検査と、再実行の結果を調べている。
