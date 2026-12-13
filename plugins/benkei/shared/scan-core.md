# セキュリティスキャンの共通手順

scan-* の各 skill が共通で従う手順。各 skill は、ここの STEP 番号に対応させて追加分だけを書く。scan は検出と判定だけを行い、修正しない。

## 用語

| 語 | 意味 |
| --- | --- |
| 層 | 調べる対象の区分。source・dependency・infrastructure |
| 観点 | 層の中で調べる問い 1 つ。injection、認可など |
| scanner | 検査用の外部ツール。gitleaks・semgrep・osv-scanner・trivy |
| 検出結果 | scan で見つかった、問題の候補 1 件。判定する前のもの |
| 調査 agent | 観点ごとにコードを読んで問題を探す。security-scan-investigator |
| 判定 agent | 検出結果が本当の問題かを判定する。security-scan-reviewer |

## 全体の流れ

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

依頼で指定された範囲を使う。無ければリポジトリ全体にする。版は `git rev-parse HEAD` で調べる。未コミットの変更があれば、版を「<SHA> と未コミットの変更」と書く。

### STEP 1.2: 道具を決める

scanner は `run_scan.py` が導入済みのものを自動で選ぶ。ここで決めることはない。リポジトリの scan コマンドは使わない。scanner が読む設定ファイル（`.gitleaks.toml` など）は、scanner が自動で読む。

## Phase 2: 検査する

完了条件: 実行状況のすべての行に状況が付き、状況が「実行済」以外の行には理由が付いている。検出結果の欄がそろっている。

### STEP 2.1: scanner を実行する

`run_scan.py` を、この文書と同じ場所の `scan/` から実行する。

```bash
python3 run_scan.py <source|dependency|infrastructure> [対象ディレクトリ]
```

Windows では `python3` を `py -3` に読み替える。ユーザーに実行を頼まない。

- scanner の選択、設定ミスの検出、除外設定の検出、secret の値の隠蔽、一時ファイルの削除は、スクリプトが行う。
- 出力は 1 行 1 件の JSON で、`type` が `status`（実行状況）、`finding`（検出結果）、`usage`（依存の使用箇所）のどれかになる。
- secret は末尾 4 文字だけが残る。それ以外の値は、読まず、転記せず、保存しない。secret が見つかったときは、その失効と再発行を報告で勧める。履歴に残った値は、消しても有効なままだから。
- scanner が未導入のとき、`status` に「未実行」と理由が出る。導入の案内は、報告の最後にまとめて 1 回だけ書く。

### STEP 2.2: 観点ごとに読む

観点表で「調査 agent が読む」と書かれた観点ごとに、調査 agent を起動する。観点は互いに独立なので、並行に起動してよい。

- 起動と結果の統合は、[独立レビュー](independent-review.md)の「論点ごとに別 agent を起動する」と「結果を統合する」に従う。
- Claude Code では `subagent_type` に `benkei:security-scan-investigator` を指定する。Codex では、会話履歴を引き継がない新規サブエージェントに、[agent 定義](../agents/security-scan-investigator.md)の本文に従うよう依頼する。
- 依頼文は [調査 agent への依頼文](scan/request-investigator.md)を埋めて渡す。ひな形の項目だけを渡し、独立レビューの依頼項目より優先する。
- 調査 agent の状況は、観点ごとに実行状況へ加える。読めない範囲が一部あれば「一部」と書く。

### STEP 2.3: 検出結果の欄をそろえる

scanner 由来は `run_scan.py` の出力のまま使う。調査 agent 由来は、次の欄に合わせて 1 件 1 行の JSON にする。

| 欄 | 調査 agent 由来の値 |
| --- | --- |
| `layer` | 層 |
| `aspect` | 観点名 |
| `tool` | `investigator` |
| `rule` | 観点名 |
| `file`・`line` | 調査 agent が返した `path:line` |
| `severity` | 空 |
| `message` | 発生条件と影響を 1 文にしたもの |

scanner 由来だけにある欄は、`commit`・`secret`（gitleaks）、`package`・`version`・`fixed`・`direct`（osv-scanner）。同じ箇所の重複は 1 件にまとめる。

## Phase 3: 判定して報告する

完了条件: 検出結果ごとに判定があり、報告が下の形式で書かれている。

### STEP 3.1: 判定を依頼する

検出結果を出した側とは別に、判定 agent を起動する。起動と結果の統合は STEP 2.2 と同じ手順に従う。Claude Code では `subagent_type` に `benkei:security-scan-reviewer` を指定し、Codex では[agent 定義](../agents/security-scan-reviewer.md)の本文に従うよう依頼する。依頼文は [判定 agent への依頼文](scan/request-reviewer.md)を埋めて渡す。ひな形の項目だけを渡す。

### STEP 3.2: 報告する

[重大度の基準](review-severity.md)で、次の形式で書く。専門用語は、初出で一言添える。

```markdown
## 結論
<1 文。何が見つかったか、または見つからなかったか>。赤 N 件、黄 N 件、緑 N 件、青 N 件。
<scan できなかった範囲があれば 1 文>。

## 実行状況
| 層 | 観点・scanner | 状況 | 理由 |
| --- | --- | --- | --- |
| source | secret・gitleaks | 実行済 | |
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
