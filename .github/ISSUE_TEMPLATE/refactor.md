---
name: Refactor
about: Propose a refactor or internal change that improves code quality.
title: "[Refactor] <Short description>"
labels: refactor
assignees: ''
---

## Description

リファクタリングの目的と背景を簡潔に書いてください。

## Motivation

なぜこの変更が必要か、期待するメリット（可読性、保守性、パフォーマンスなど）を記載してください。

## Design

リファクタリング後にコードがどのような構造であるべきか、具体的な変更点を説明してください。必要に応じて、クラス図やコードスニペットを用いて説明してください。

### Scope / Impact

- 変更対象のモジュールやファイル一覧
- 既存のAPIや外部インタフェースへの影響の有無

### Out of Scope

- 今回のリファクタリングでは触れない部分や、将来的な改善候補として残す部分を明記してください。

## Acceptance Criteria

| # | 期待する振る舞い | 検証方法（既存テスト更新 / 追加テスト / 手動） |
|---|---|---|
| AC1 | | |
| AC2 | | |

## Proposed Changes

- `file a` - 〜の変更
    - 具体的な変更点（関数名の変更、モジュール分割、型導入など）を箇条書きで記載
- `file b` - 〜の変更
    - 具体的な変更点を箇条書きで記載

## Migration / Backward Compatibility

互換性に関する注意点と、必要なら移行手順を記載してください。
