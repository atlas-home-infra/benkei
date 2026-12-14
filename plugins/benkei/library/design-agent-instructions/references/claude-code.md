# Claude Code の置き場

公式文書 [How Claude remembers your project](https://code.claude.com/docs/en/memory) に基づく。2026-12 に参照した。実機での読み込みは検証していない。版で動作が変わるため、下の検証手順で調べる。

| 置き場 | 仕組み | 読み込まれる時点 |
| --- | --- | --- |
| 毎回読む規約 | 作業ディレクトリとその上位の `CLAUDE.md`・`.claude/CLAUDE.md`・`CLAUDE.local.md`。`CLAUDE.local.md` は個人用で、コミット対象外にする | 起動時 |
| 毎回読む規約 | `paths` のない `.claude/rules/**/*.md` | 起動時 |
| 対象のパスの規約 | `paths` を持つ `.claude/rules/**/*.md` | 一致するファイルを Read・Write・Edit で扱ったとき。`cat`・`head` で 1 ファイルを読む場合も含む |
| 対象のパスの規約 | 作業ディレクトリ配下の `CLAUDE.md` | そのディレクトリのファイルを読む・書く・編集したとき |

```markdown
---
paths:
  - "src/api/**/*.ts"
---
- <する・しない>
```

- `paths` は `.claude` を含むディレクトリからの相対 glob。`~/.claude/rules/` は作業ディレクトリが基準。frontmatter が YAML として解釈できないと、毎回読む規約になる。
- `@path` はファイルを取り込む。相対パスは書いたファイルが基準で、最大 4 段。起動時の文脈量は減らない。
- `AGENTS.md` を直接読むのは v2.1.277 以降で、既定では作業ディレクトリと上位に `CLAUDE.md`・`.claude/CLAUDE.md`・`CLAUDE.local.md` がない場合。両方のランタイムで同じ本文を使うなら、`CLAUDE.md` に `@AGENTS.md` を書く。
- `CLAUDE.md` は 1 ファイル 200 行未満が目安。
- 未検証: 一致するパスに新規ファイルを作るときに rule が読まれるか。文書は Write を挙げているが、新規作成に触れた記載は見つかっていない。

検証: 新しいセッションで `/context all` の Memory files を調べる。後から読まれるファイルは、対象を読んだ後に [InstructionsLoaded hook](https://code.claude.com/docs/en/hooks#instructionsloaded) の記録で調べる。
