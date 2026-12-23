# サブエージェントに任せる

agent は作業の種類で分ける。DevOps の段階と対象の違いは、依頼で渡す skill で扱う。

| 作業の種類 | agent | ファイル変更 |
| --- | --- | --- |
| 影響範囲の調査、原因の切り分け | [investigator](../agents/investigator.md) | しない |
| 解決策の比較 | [solution-designer](../agents/solution-designer.md) | しない |
| 実装 | [implementer](../agents/implementer.md) | する |
| レビュー | [独立レビュー](independent-review.md)と[scan](scan-core.md)の agent | しない |
| 検証の実行 | [verifier](../agents/verifier.md) | しない |
| 反映 | [deployer](../agents/deployer.md) | 計画にある定義だけ |

- Claude Code では Agent ツールの `subagent_type` に `benkei:<agent 名>` を指定する。Codex では、会話履歴を引き継がない新規サブエージェントに、agent 定義の本文に従うよう依頼する。
- 依頼には、担当する問いまたは作業単位、受入条件、対象と版、使う skill の絶対パス、agent 定義の絶対パスを含める。agent は、定義の手順に加えて、渡された skill に従う。定義の制限と skill が食い違う場合は、厳しい側に従う。
- コードを扱う依頼には、対象の[言語ごとの知識](languages/README.md)の絶対パスを含める。
- 依頼が小さく、分けても独立性や並列化の利点がなければ、親 agent が行う。
- ユーザーへの質問と承認の取得は、親 agent が行う。
