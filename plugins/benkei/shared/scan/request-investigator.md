# 調査 agent への依頼文

security-scan-investigator に渡す依頼文のひな形。`<>` を埋めて、そのまま渡す。この 5 項目だけを渡す。scanner の出力は、調査 agent が独立に調べるために渡さない。

```text
担当する層: <source | dependency | infrastructure>
担当する観点: <観点名>
調べる範囲: <ディレクトリやファイルのパス。リポジトリ全体なら「リポジトリ全体」>
見ること: <skill の対応表の、その観点の「探す箇所」と「見ること」>
agent 定義の絶対パス: <security-scan-investigator.md の絶対パス>
```
