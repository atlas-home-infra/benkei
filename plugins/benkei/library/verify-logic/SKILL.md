---
name: verify-logic
description: 実装した計算ロジック・業務ルール・アルゴリズムの正しさを、言語ごとの道具で検証する。道具は型検査、性質ベーステスト、ミューテーションテスト、分岐カバレッジ、ファジング・モデル検査。Python・TypeScript・Rust・Go・Java・C# に対応し、言語別の手順は references/ にある。既存テストを実行して証跡を残すだけなら verify-changes、数式の証明は verify-equation、状態遷移は verify-workflow を使う。
metadata:
  capability: verify
  domain: software,simulation
  technology: python,typescript,rust,go,java,csharp
  phase: code,test
  visibility: public
---

# ロジックを検証する

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

## 判断基準

- 正しさは、入力の全域で成り立つ性質を性質ベーステストで確かめて主張する。性質は不変条件、逆関数、既知解との一致、単調性、保存量。
- テストが実装の誤りを検出できるかを、ミューテーションテストで確かめる。生き残った変異は、テスト不足か等価変異かを判断する。
- カバレッジは分岐で見る。数値は目標ではなく、通っていない分岐を探すために使う。
- ファジングとモデル検査は強い道具なので、入力の解析、unsafe、境界処理のような誤りの影響が大きい箇所に絞る。
- プロジェクトに既にある道具と設定を優先する。新しい道具は開発用依存として追加し、追加の理由を報告する。

## Phase 1: 対象と性質を決める

完了条件: 検証する関数と、確かめる性質・前提が列挙されている。

### STEP 1.1: 対象を絞る

変更された計算ロジックのうち、I/O から切り離された関数を対象にする。切り離されていなければ、その旨を報告する。切り離しの基準は implement-logic にある。

### STEP 1.2: 性質を書き出す

[テスト設計](../../shared/test-design.md)の分岐表を作り、関数ごとに入力の定義域、成り立つべき性質、既知の参照値、許容誤差を書き出す。数式の正しさ自体を証明する必要があれば verify-equation を使う。

## Phase 2: 言語別に検証する

完了条件: 型検査・性質ベーステスト・ミューテーションテスト・分岐カバレッジを実行し、結果を把握している。

### STEP 2.1: 言語の手順を読む

対象の言語の手順を読む。

| 言語 | 手順 |
| --- | --- |
| Python | [references/python.md](references/python.md) |
| TypeScript・JavaScript | [references/typescript.md](references/typescript.md) |
| Rust | [references/rust.md](references/rust.md) |
| Go | [references/go.md](references/go.md) |
| Java | [references/java.md](references/java.md) |
| C# | [references/csharp.md](references/csharp.md) |

その他の言語は、型・静的検査、性質ベーステスト、ミューテーションテスト、分岐カバレッジの 4 種に相当する道具をプロジェクトから探して使う。

### STEP 2.2: 順に実行する

型検査 → 性質ベーステスト → ミューテーションテスト → 分岐カバレッジの順に実行する。前の段階で見つかった誤りを直してから次へ進む。ミューテーションテストは、各言語の「差分だけに実行する」の方法で変更箇所に絞る。

## Phase 3: 結果を報告する

完了条件: 見つかった誤り、追加したテスト、残る弱点が報告されている。

### STEP 3.1: 結果をテストに残す

性質ベーステストが見つけた反例は、最小化された入力で通常のテストとして残す。

### STEP 3.2: 報告する

- 生き残った変異は、追加したテストで検出できるようにしたもの、理由つきで等価変異と判断したもの、未対応のものに分ける。
- 実行できなかった道具は、理由とともに未実施として書く。

## CI で実行する

- PR では、各言語の「差分だけに実行する」の方法で変更箇所だけに実行する。差分を求めるため、checkout で base の履歴を取得する（GitHub Actions は `fetch-depth: 0`）。
- コード全体への実行は時間がかかるため、週 1 回の定期実行のジョブに分ける。
- 結果のファイルは、失敗時も CI の成果物として保存する。
