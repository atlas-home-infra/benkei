# 判定 agent への依頼文

security-scan-reviewer に渡す依頼文のひな形。`<>` を埋めて、そのまま渡す。この 6 項目だけを渡す。検出結果は `sanitize_findings.py` を通した後のものに限る。

```text
担当する層: <source | dependency | infrastructure>
担当する観点: <観点名。scanner の検出結果なら scanner 名>
検出結果: <1 件 1 行の JSON。規則 ID・ファイル・行・重大度・発生条件・影響>
調べた入口の一覧: <調査 agent が返した一覧。scanner の検出結果なら「なし」>
対象の版: <コミットの SHA>
agent 定義の絶対パス: <security-scan-reviewer.md の絶対パス>
```
