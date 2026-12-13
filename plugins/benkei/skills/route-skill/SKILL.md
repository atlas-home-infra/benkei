---
name: route-skill
description: Benkei Skill Library から今のタスクに合う skill を探して読み込む。設計・実装・レビュー・検証・原因調査・リリース・運用など DevOps の作業を始めるとき、タスクが切り替わったとき、使える skill が分からないときに使う。プロジェクトや他のプラグインの skill を名前の印象で選ぶ前にも、ここで候補を確かめる。同じ作業の skill がプロジェクトにあれば、そちらを優先する。
metadata:
  capability: analyze
  phase: any
  visibility: public
---

# Skill Library から skill を選ぶ

Benkei の Skill Library（ネイティブに発見されない skill を含む）から、今のタスクに必要な skill を選んで読み込む。skill 本文は一度に全部読まない。候補の metadata を見て絞り込み、選んだものだけ読む。

## 判断基準

- capability は、skill の名前ではなく作業の中身で決める。

  | 作業の中身 | capability |
  | --- | --- |
  | 指示・影響範囲・作業候補を調べて整理する | analyze |
  | 何をどう作るかを決める（仕様・契約・ロジック・責務・配置・ネットワーク） | design |
  | 決まったものをコード・設定にする | implement |
  | 決まった内容を文書・Issue・PR に書く | write |
  | 変更・Issue・構成を評価する | review |
  | 正しさを確かめる（テスト・形式検証） | verify |
  | 失敗・誤動作・性能の原因を調べる | troubleshoot |
  | 本番環境を操作する | operate |

  「仕様書を書く」でも、中身を決める段階なら design を選ぶ。決めた内容を文書にする段階で write に移る。
- プロジェクトの規約と skill は、benkei の既定より優先する。同じ作業の skill がプロジェクトにあれば、benkei の skill ではなくプロジェクトの skill を選ぶ。
- 存在を確かめていない skill 名を使わない。使う skill は、検索結果か、ランタイムが一覧に出したものから選ぶ。
- 合う skill がなければ、無いと伝えて通常どおり作業する。無理に当てはめない。

- [説明や記述の構造を決める](../../shared/structure-work.md)。
- 選んだ skill の実行後は、[実行結果を確認する](../../shared/verify-outcome.md)。

## Phase 1: 候補を出す

完了条件: タスクに合いそうな skill の候補が、metadata と description つきで手元にある。

### STEP 1.1: 検索条件を組む

タスク・担当・プロジェクトの技術構成から、分かる軸だけを決める。分からない軸は指定しない（指定しなければ除外されない）。

- `phase`: plan / code / build / test / release / deploy / operate / monitor
- `capability`: 上の表で決める
- `domain`: software / simulation / infrastructure / frontend / backend / data / security / docs
- `technology`: 言語・ツール名（例 `python`, `terraform`）

### STEP 1.2: 検索する

この SKILL.md と同じディレクトリの `scripts/search.py` を実行する。Windows では `python3` を `py -3` に読み替える。

```bash
python3 <このskillのディレクトリ>/scripts/search.py --capability design --query "契約 出力"
```

0 件なら条件を減らして再検索する。全件は `--list`。

## Phase 2: 選んで読み込む

完了条件: 選んだ skill の本文を読み、どれを使うかをユーザーに伝えている。

### STEP 2.1: 適用を判断する

候補の description と metadata を読み、タスクに本当に合うものだけを選ぶ。metadata の絞り込みは機械的な前処理にすぎない。

### STEP 2.2: 読み込む

選んだ skill の `skill_md`（絶対パス）を読み、その手順に従う。skill 内の `references/`・`scripts/` などの相対パスは、その SKILL.md のディレクトリを基準に解決する。

### STEP 2.3: 伝える

どの skill を使うか（または使わないか）を一行で伝える。タスクが変わるまで、毎回のメッセージで検索し直さない。
