# セキュリティスキャンの共通手順

scan-* の各 skill が共通で従う手順。各 skill は、ここの STEP 番号に対応させて追加分だけを書く。scan は検出と判定だけを行い、修正しない。

```mermaid
flowchart LR
  A[対象を決める] --> B[scanner を実行する]
  A --> C[security-scan-investigator が観点ごとに読む]
  B -->|findings| D[security-scan-reviewer が判定する]
  C -->|findings| D
  D --> E[報告する]
```

## 判断基準

- プロジェクトに scan のコマンドや設定があれば、それを使う。
- scanner の出力は findings であり、脆弱性の確定ではない。判定は security-scan-reviewer が行う。
- secret が見つかったら、値を報告に書かない。ファイルと行だけを書く。

## Phase 1: 対象を決める

完了条件: scan する範囲、使う scanner、読む観点が決まっている。

### STEP 1.1: 範囲を決める

依頼で指定された範囲を使う。無ければリポジトリ全体にする。

### STEP 1.2: 道具を調べる

プロジェクトの scan コマンドを AGENTS.md・Makefile・CI 設定で探す。無ければ [setup](setup/README.md) の `check_tools.py` で、各 skill が挙げる scanner が導入済みか調べる。未導入なら導入手順を示してユーザーに尋ねる。scanner が無くても、観点ごとの読解は進める。

## Phase 2: 検査する

完了条件: scanner の結果と観点ごとの読解結果が、findings として手元にある。

### STEP 2.1: scanner を実行する

JSON 出力で実行し、出力を作業ツリーの外に置く。scan 結果をコミットしない。

### STEP 2.2: 観点ごとに読む

各 skill が挙げる観点ごとに security-scan-investigator を起動し、scanner が拾えない論理上の問題を探させる。観点は互いに独立なので並行に起動してよい。Claude Code では `subagent_type` に `benkei:security-scan-investigator` を指定する。依頼には層、観点、範囲、各 skill の見ること、agent 定義の絶対パスを含める。

### STEP 2.3: findings に整える

層・観点・ファイル・行・規則 ID・scanner の重大度を1件1行にする。同じ箇所の重複は1件にまとめる。

## Phase 3: 判定して報告する

完了条件: findings ごとに判定があり、報告に未実行の範囲と未検証の事項が書かれている。

### STEP 3.1: 判定を依頼する

[独立レビュー](independent-review.md)の手順で、findings を出した側とは別に security-scan-reviewer を起動する。Claude Code では `subagent_type` に `benkei:security-scan-reviewer` を指定する。

### STEP 3.2: 報告する

[重大度の基準](review-severity.md)で、重大度順に書く。誤検知は理由を添えて分ける。scan しなかった範囲は、理由とともに未実行として書く。
