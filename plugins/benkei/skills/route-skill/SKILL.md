---
name: route-skill
description: Benkei Skill Library から今のタスクに合う skill を探して読み込む。設計・実装・レビュー・検証・運用など DevOps の作業で専門的な手順が要りそうなとき、タスクが切り替わったとき、使える skill が分からないときに使う。
metadata:
  capability: analyze
  phase: any
  visibility: public
---

# route-skill — Skill Library のルーティング

Benkei の Skill Library（ネイティブに発見されない skill を含む）から、今のタスクに必要な skill を選んで読み込む。
skill 本文はすべて一度に読まない。候補の metadata を見て絞り込み、選んだものだけ読む。

## 手順

1. **検索条件を組む。** タスク・担当・Project の技術構成から、分かる範囲で次を決める。分からない軸は指定しない（指定しなければ除外されない）。
   - `phase`: plan / code / build / test / release / deploy / operate / monitor
   - `capability`: analyze / design / implement / review / validate / verify / write / troubleshoot / operate
   - `domain`: software / simulation / infrastructure / frontend / backend / data / security / docs
   - `technology`: 言語・ツール名（例 `go`, `terraform`）
2. **候補を出す。** この SKILL.md と同じディレクトリの `scripts/search.py` を実行する。

   ```bash
   python3 <このskillのディレクトリ>/scripts/search.py --phase code --capability review --query "PR レビュー"
   ```

   Windows では `python3` を `py -3` に読み替える。結果が 0 件なら条件を減らして再検索する。全件は `--list`。
3. **適用を判断する。** 候補の `description` と `metadata` を読み、タスクに本当に合うものだけ選ぶ。合うものが無ければ、無いと伝えて通常どおり作業する。無理に当てはめない。
4. **読み込む。** 選んだ skill の `skill_md`（絶対パス）を読み、その手順に従う。skill 内の `references/`・`scripts/` などの相対パスは、その SKILL.md のディレクトリを基準に解決する。
5. どの skill を使ったか（または使わなかったか）をユーザーに一行で伝える。

## 注意

- 毎回のメッセージで実行する必要はない。タスクが変わったとき、専門的な手順が要りそうなときに使う。
- metadata の絞り込みは機械的な前処理にすぎない。最終的な適用判断は description と本文で行う。
