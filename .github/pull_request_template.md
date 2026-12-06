# 概要

<!-- 関連 issue（例: Closes #79）と、変更の目的・背景を簡潔に。issue の範囲外の変更を含める場合は、その理由も書く -->

Closes #

# 影響範囲

<!-- レビュアーに見てほしい点、影響しそうな機能 -->

## 確認して欲しい点

<!-- 3点以内に絞る。設計判断 > 影響範囲 > 未検証 の優先で選ぶ -->

## 懸念点

# 実装

## 変更内容

<!-- 領域ごとに、変えたことと対応するコミット（短縮SHA）を書く。領域の例: skill / router / tools / CI / ドキュメント -->

| 領域 | 変更内容 | コミット |
| --- | --- | --- |
| | | `abc1234` |

## ACとの対応

<!-- 実装箇所は「エイリアス:L10-L25」で書き、下のエイリアス表に対象ファイルへのコミット固定リンクを置く。issue から移動した・未達の AC は、理由と移動先を書く -->

| エイリアス | 対象ファイル |
| --- | --- |
| `alias` | [plugins/benkei/library/<skill>/SKILL.md](https://github.com/atlas-home-infra/benkei/blob/SHA/plugins/benkei/library/<skill>/SKILL.md) |

| AC | 実装箇所 | 実装詳細 |
| --- | --- | --- |
| AC1 | `alias:L10-L25` | |
| AC2 | | |

# おこなった動作確認

<!-- 実際に実行したコマンドと結果を書く。未実施の項目は [ ] のままにして理由を書く -->

- [ ] 生成物・語彙・リンクの検証
  - input
    ```bash
    python3 tools/build.py --check
    python3 tools/release.py bump-check origin/main
    ```
  - output
    - 成功 / 失敗（エラー内容）
- [ ] ランタイムでの動作確認
  - input: Claude Code / Codex で実行したプロンプト・skill
  - output: 選ばれた skill と結果（未実施の場合は理由を記載）

# その他

<!-- レビュアーへのメッセージなど。本文は現在の状態だけを書く。レビュー対応・追加コミット・方針変更などの履歴は本文でなくPRコメントに残す -->
