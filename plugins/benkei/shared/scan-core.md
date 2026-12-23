# セキュリティスキャンの共通手順

scan-* の各 skill が共通で従う手順。各 skill は、ここの STEP 番号に対応させて追加分だけを書く。scan は検出と判定だけを行い、修正しない。用語（層・観点・検出結果・scanner・調査 agent・判定 agent）は[用語集](glossary.md)に従う。

```mermaid
flowchart LR
  A[run_scan.py が scanner を実行する] --> C[検出結果と実行状況]
  B[調査 agent が観点ごとに読む] --> C
  C --> D[判定 agent が判定する]
  D --> E[報告する]
```

## Phase 1: 対象を決める

完了条件: 範囲と対象の版が決まっている。

### STEP 1.1: 範囲と版を決める

依頼で指定された範囲を使う。無ければリポジトリ全体にする。版は `git rev-parse HEAD` で調べる。未コミットの変更があれば「<SHA> と未コミットの変更」と書く。

### STEP 1.2: 道具を決める

scanner は、各 skill が挙げるものを `run_scan.py` が導入済みの範囲で自動で選ぶ。リポジトリの scan コマンドは使わない。

## Phase 2: 検査する

完了条件: 実行状況のすべての行に状況が付き、「実行済」以外の行には理由が付いている。

### STEP 2.1: scanner を実行する

この文書と同じ場所の `scan/run_scan.py` を実行する。Windows では `python3` を `py -3` に読み替える。ユーザーに実行を頼まない。

```bash
python3 run_scan.py <source|dependency|infrastructure> [対象ディレクトリ] [--offline]
```

- 出力は 1 行 1 件の JSON。`type` が `status`（実行状況）か `finding`（検出結果）。
- secret は、失効させる値を区別できるよう、32 文字以上のものだけ末尾 4 文字が出る。それ以外の値は、読まず、転記せず、保存しない。secret が見つかったときは、その失効と再発行を報告で勧める。履歴に残った値は、消しても有効なままだから。
- 「未実行」の scanner は、導入の案内を報告の最後に 1 回だけ書く。

### STEP 2.2: 観点ごとに読む

skill の観点表で「調査 agent が読む」層は、観点ごとに調査 agent を起動する。観点は互いに独立なので、並行に起動してよい。

- 起動と結果の統合は、[独立レビュー](independent-review.md)の「論点ごとに別 agent を起動する」と「結果を統合する」に従う。ひな形の項目は、独立レビューの依頼項目より優先する。
- Claude Code では `subagent_type` に `benkei:security-scan-investigator` を指定する。Codex では、会話履歴を引き継がない新規サブエージェントに、[agent 定義](../agents/security-scan-investigator.md)の本文に従うよう依頼する。
- 調査 agent が返した問題は、そのまま検出結果に加える。状況は、観点ごとの行として実行状況に加える。

```text
担当する層: <source | infrastructure>
担当する観点: <観点名>
調べる範囲: <STEP 1.1 で決めた範囲の絶対パス>
見ること: <skill の観点表の「探す箇所」と「見ること」>
agent 定義の絶対パス: <security-scan-investigator.md の絶対パス>
```

## Phase 3: 判定して報告する

完了条件: 検出結果ごとに判定があり、報告が下の形式で書かれている。

### STEP 3.1: 判定を依頼する

検出結果を出した側とは別に、判定 agent を起動する。起動と結果の統合は STEP 2.2 と同じ手順に従う。Claude Code では `subagent_type` に `benkei:security-scan-reviewer` を指定し、Codex では[agent 定義](../agents/security-scan-reviewer.md)の本文に従うよう依頼する。

```text
担当する層: <source | dependency | infrastructure>
担当する観点: <観点名または scanner 名>
検出結果: <finding の行。1 件 1 行の JSON>
見ること: <skill の観点表の「見ること」>
調べた入口の一覧: <調査 agent が返した一覧。scanner の検出結果だけなら「なし」>
調べる範囲: <STEP 1.1 で決めた範囲の絶対パス>
対象の版: <STEP 1.1 で決めた版>
agent 定義の絶対パス: <security-scan-reviewer.md の絶対パス>
```

### STEP 3.2: 報告する

[重大度の基準](review-severity.md)で、次の形式で書く。専門用語は、初出で一言添える。

```markdown
## 結論
<1 文。何が見つかったか、または見つからなかったか>。赤 N 件、黄 N 件、緑 N 件、青 N 件。
<調べられなかった範囲があれば 1 文>。

## 実行状況
| 層 | 観点・scanner | 状況 | 理由 |
| --- | --- | --- | --- |
| source | secret（履歴）・gitleaks | 実行済 | |
| source | 認可 | 一部 | docs/ を読めなかった |

## 指摘
### [赤] <見出し 1 行>
- 箇所: ファイル:行
- 起きること: <発生条件と影響>
- 対応: <必要な対応>

## 判定できなかったもの
- ファイル:行 → 判定に足りなかった情報

## 誤検知
- ファイル:行 → 誤検知と判断した理由
```

- 状況は、実行済・一部・未実行・失敗・除外あり のどれかで書く。
- 「問題は見つからなかった」と書けるのは、すべての行が「実行済」で、指摘と判定できなかったものがないときだけ。それ以外は、結論に未実行・失敗・一部・除外あり のどれがあるかを書く。
- 指摘は重大度順に並べる。指摘のない節は省く。
