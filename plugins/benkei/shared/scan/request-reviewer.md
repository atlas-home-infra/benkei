# 判定 agent への依頼文

判定 agent（security-scan-reviewer）に渡す依頼文のひな形。`<>` を埋めて、そのまま渡す。この 7 項目だけを渡す。

```text
担当する層: <source | dependency | infrastructure>
担当する観点: <観点名または scanner 名>
検出結果: <`run_scan.py` が出した finding の行と、STEP 2.3 で整えた調査 agent 由来の行。1 件 1 行の JSON>
使用箇所: <依存の層だけ。`run_scan.py` が出した usage の行。他の層は「なし」>
調べた入口の一覧: <調査 agent が返した一覧。scanner の検出結果だけなら「なし」>
対象の版: <STEP 1.1 で決めた版>
agent 定義の絶対パス: <security-scan-reviewer.md の絶対パス>
```
