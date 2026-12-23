<img src="plugins/benkei/assets/icon.svg" alt="" width="96" align="right">

# Benkei

Claude Code・Codex 向けの DevOps 横断 Agent Toolkit。
Skill を一つの Library で管理し、`route-skill` が必要な Skill だけを探して読み込む。

## インストール

```bash
# Claude Code
claude plugin marketplace add "atlas-home-infra/benkei#dist/claude"
claude plugin install benkei@benkei

# Codex
codex plugin marketplace add atlas-home-infra/benkei --ref dist/codex
codex plugin add benkei@benkei
```

## 利用する

`route-skill` に作業を伝えると、候補を検索して該当 skill を読み込む。`review-changes`・`implement-repo-commands`・`triage-work` は直接呼び出せる。

チェックアウトしたリポジトリで一覧を調べる。

```bash
python3 plugins/benkei/skills/route-skill/scripts/search.py --list
```

- [外部ツールの導入](plugins/benkei/shared/setup/README.md)
- [独立レビューの依頼方法](plugins/benkei/shared/independent-review.md)
- [サブエージェントの分担](plugins/benkei/shared/delegation.md)
- [正本・生成・リリースの規約](AGENTS.md)
