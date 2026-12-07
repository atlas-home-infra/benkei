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

通常の変更は現在のバージョンで検証し、リリース時にまとめてバージョンを上げる。`main` の CI 成功後、配布済みより新しい版が `dist/claude`・`dist/codex` に push された時点で、そのランタイムのリリースが完了する。

## Skill

| 種類 | Skill |
| --- | --- |
| 分析 | translate, explore |
| 計画 | write-issue, review-issue |
| 設計 | decide-logic, assign-responsibilities, decide-implementation-location, design-contract, design-network, design-ci-cd |
| 実装 | implement-interface, implement-logic, implement-infra, implement-data, implement-observability |
| 検証 | verify-changes, verify-logic（Python・TypeScript・Rust）, verify-workflow（TLA+）, verify-equation（Lean 4） |
| レビュー | review-changes, review-trust-boundary, review-dependencies |
| 原因調査 | troubleshoot-build, troubleshoot-bug, troubleshoot-performance |
| リリース・運用 | write-release, run-deploy, write-runbook, respond-incident |
| 文書 | write-docs, write-pr |

外部ツールの導入は [setup](plugins/benkei/shared/setup/README.md)。

`expose` に入れた Skill はランタイムが直接発見する。それ以外は `route-skill` 経由で読み込む。

Claude Code では `benkei:principles-reviewer` をサブエージェントとして指定すると、差分を受入条件・開発原則・該当する Google AIP と照合できる。 [独立レビューの依頼方法](plugins/benkei/shared/independent-review.md)

## 構成

```
benkei.config.json        expose（ネイティブ発見させる skill）
schemas/vocabulary.json   metadata の語彙
tools/build.py            index・露出コピーの生成、語彙・リンク検証（--check）
tools/release.py          バージョン検証、ランタイム別の配布物組み立て
plugins/benkei/
  library/<skill>/        Skill の正本
  shared/                 複数 skill の共通文書
  skills/route-skill/     router
  skills/<skill>/, index.json   生成物
```

開発の規約は [AGENTS.md](AGENTS.md)。設計の背景は Notion「Agent Skillsの管理設計 — DevOps横断のSkill Libraryと動的ルーティング」。
