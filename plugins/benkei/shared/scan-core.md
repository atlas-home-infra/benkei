# セキュリティスキャンの共通手順

scan-* の各 skill が共通で従う手順。各 skill は、ここの STEP 番号に対応させて追加分だけを書く。scan は検出と判定だけを行い、修正しない。

用語は次の意味で使う。

- 層: 調べる対象の区分。source・dependency・infrastructure。
- 観点: 層の中で調べる問い 1 つ。injection、認可など。
- 検出結果: scan で見つかった、問題の候補 1 件。判定する前のもの。

```mermaid
flowchart LR
  A[対象を決める] --> B[scanner を実行する]
  A --> C[investigator が観点ごとに読む]
  B --> D[検出結果に整える]
  C --> D
  D --> E[reviewer が判定する]
  E --> F[報告する]
```

## Phase 1: 対象を決める

完了条件: 範囲、使う scanner、読む観点が決まり、層ごとの実行状況の表が作られている。

### STEP 1.1: 範囲を決める

依頼で指定された範囲を使う。無ければリポジトリ全体にする。

### STEP 1.2: 道具を調べる

プロジェクトの scan コマンドと設定を AGENTS.md・Makefile・CI 設定で探し、あればそれを使う。無ければ [setup](setup/README.md) の `check_tools.py` で、各 skill が挙げる scanner が導入済みか調べる。未導入なら導入手順を示してユーザーに尋ねる。導入されなかった scanner は、実行状況の表に「未実行」と理由を書き、観点ごとの読解は進める。

リポジトリの除外設定（`.gitleaks.toml`、`.semgrepignore` など）で除外された範囲は、実行状況の表に「除外」と範囲を書く。

## Phase 2: 検査する

完了条件: 実行状況の表のすべての行に、状況（実行済・未実行・失敗・除外）と理由が付いている。検出結果は secret の値を含まない形に整っている。

### STEP 2.1: scanner を実行する

1. 新しい一時ディレクトリを OS の一時領域に作り、scanner の JSON 出力をそこへ書く。作業が終わったら、そのディレクトリを消す。
2. scanner の終了コードと出力を調べる。異常終了、または出力が空で終了コードが 0 でない場合は「失敗」と書く。
3. 出力は この文書と同じ場所の `scan/sanitize_findings.py` に `python3 sanitize_findings.py <gitleaks|semgrep|trivy> <出力ファイル>` の形で通してから読む。osv-scanner の出力は、そのまま読んでよい。Windows では `python3` を `py -3` に読み替える。

secret の値は、このスクリプトが末尾 4 文字だけを残す。会話・報告・agent への依頼には、通した後の検出結果だけを書く。値の全体は、読まず、転記せず、保存しない。secret が見つかったときは、その secret の失効と再発行を報告で勧める。履歴に残った値は、消しても有効なままだから。

### STEP 2.2: 観点ごとに読む

各 skill が挙げる観点ごとに security-scan-investigator を起動し、scanner が拾えない論理上の問題を探させる。観点は互いに独立なので、並行に起動してよい。

- 起動と結果の統合は、[独立レビュー](independent-review.md)の「論点ごとに別 agent を起動する」と「結果を統合する」に従う。
- Claude Code では `subagent_type` に `benkei:security-scan-investigator` を指定する。Codex では会話履歴を引き継がない新規サブエージェントに、[agent 定義](../agents/security-scan-investigator.md)の本文に従うよう依頼する。
- 依頼文は [調査 agent への依頼文](scan/request-investigator.md) のひな形を埋めて渡す。ひな形の 5 項目だけを渡す。

### STEP 2.3: 検出結果に整える

次の欄を 1 件 1 行にする。

| 欄 | scanner 由来 | investigator 由来 |
| --- | --- | --- |
| 層・観点 | skill の対応表から決める | investigator が返した観点 |
| ファイル・行 | scanner の出力 | investigator が返した `path:line` |
| 規則 ID | scanner の規則 ID | 観点名 |
| scanner の重大度 | scanner の出力 | 空 |
| 発生条件・影響 | scanner のメッセージ | investigator が返した文 |

同じ箇所の重複は 1 件にまとめる。investigator が返した「調べた入口の一覧」は、検出結果とは別に残す。見つからなかった観点も、実行状況の表に「実行済」と書く。

## Phase 3: 判定して報告する

完了条件: 検出結果ごとに判定があり、報告が下の形式で書かれている。

### STEP 3.1: 判定を依頼する

検出結果を出した側とは別に、security-scan-reviewer を起動する。起動と結果の統合は STEP 2.2 と同じ手順に従う。Claude Code では `subagent_type` に `benkei:security-scan-reviewer` を指定し、Codex では [agent 定義](../agents/security-scan-reviewer.md)の本文に従うよう依頼する。依頼文は [判定 agent への依頼文](scan/request-reviewer.md) のひな形を埋めて渡す。ひな形の 6 項目だけを渡す。

### STEP 3.2: 報告する

[重大度の基準](review-severity.md)で、次の形式で書く。

```markdown
## 結論
赤 N 件、黄 N 件。次にすること: <1 文>。

## 実行状況
| 層 | 観点・scanner | 状況 | 理由 |
| --- | --- | --- | --- |
| source | gitleaks | 実行済 | |
| source | 認可 | 未実行 | 対象のディレクトリを読めなかった |

## 指摘
[赤] ファイル:行 → 発生条件 → 影響 → 必要な対応

## 誤検知
ファイル:行 → 誤検知と判断した理由
```

- 状況は、実行済・未実行・失敗・除外のどれかで書く。
- 「実行済」だけの行が並び、赤・黄の指摘がないときに限り、「問題は見つからなかった」と書く。未実行・失敗・除外が 1 行でもあれば、結論に「未実行・失敗・除外あり」と書く。
- 指摘は重大度順に並べる。
