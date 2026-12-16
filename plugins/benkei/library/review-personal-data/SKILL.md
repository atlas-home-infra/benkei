---
name: review-personal-data
description: 個人情報がリポジトリに記録されていないか、Issue・PR・コミットなど公開する内容に含まれていないかを調べ、mask する。メールアドレス・電話番号・郵便番号・個人番号・カード番号・ホームディレクトリのパスは script で検出し、氏名・社員番号・顧客名はエージェントが読んで判定する。報告には値をそのまま出さず、mask では同じ値を同じ仮の値に置き換える。API Key・トークンなどの秘密値には使わない。
metadata:
  capability: review
  domain: security,docs,data
  technology: any
  phase: plan,code,release
  visibility: public
---

# 個人情報を調べて mask する

[説明や記述の構造を決める](../../shared/structure-work.md)。報告前に [実行結果を検証する](../../shared/verify-outcome.md)。

## 判断基準

- 報告・会話・コミットメッセージに、検出した値をそのまま書かない。場所・種類・仮の値だけを書く。
- 利用先が公開を認める値（例示用のアドレス、公開している連絡先）は、除外に指定して報告から外す。除外は利用先の定義を優先し、無ければユーザーに尋ねる。
- 調べられなかった対象（画像、読めない形式のファイル）は「未検査」として報告し、「問題なし」に含めない。
- ファイルの書き換えは、対象と仮の値を示して承認を得てから行う。git の履歴の書き換えは、影響（コミット ID の変更、fork・clone に残る値）を示して別に承認を得る。

## Phase 1: 対象を決める

完了条件: 場面、調べる対象、除外する値が決まっている。

### STEP 1.1: 場面を決める

| 場面 | 対象 | script の入力 |
| --- | --- | --- |
| 投稿前 | Issue・PR の本文とコメント、コミットメッセージ、添付画像 | 本文を `--stdin` で渡す |
| リポジトリの点検 | 追跡ファイル、テストデータ、ログ | PATH を省くと git の追跡ファイル全体 |
| 履歴の点検 | git の履歴 | `git log -p --all` の出力を `--stdin` で渡す |

### STEP 1.2: 除外を決める

利用先の規約・既存の除外ファイルを探し、除外する値を 1 行 1 件のファイルにする。書き方は fnmatch 形式（`*@corp.example`）。

## Phase 2: 検出する

完了条件: 形式で判定できる値と、文脈で判定する値の検出結果がそろい、未検査の対象が一覧になっている。

### STEP 2.1: 形式で判定できる値を検出する

```bash
python3 scripts/scan_personal.py --allow-file <除外ファイル> [PATH ...]
python3 scripts/scan_personal.py --stdin --allow-file <除外ファイル> < body.md
git log -p --all | python3 scripts/scan_personal.py --stdin --allow-file <除外ファイル>
```

出力は `<場所>:<行>: <種類>: <仮の値>`。Office 形式（docx・xlsx・pptx・odt・ods・odp）は中の XML を調べ、場所を `<ファイル>!<部品>` で示す。Windows では `py -3` で実行する。

### STEP 2.2: 文脈で判定する値を読む

氏名、社員番号などの識別子、顧客名、それらを含むファイル名を、テストデータ・ログ・本文から読んで判定する。画像は読める範囲で内容を見て、読めなければ未検査にする。

## Phase 3: 報告して mask する

完了条件: 報告を提示し、承認された範囲の mask が済んで、再検出で残りが無いことを調べている。

### STEP 3.1: 報告する

場所・種類・仮の値と、未検査の対象を示す。投稿前の場面で検出があれば投稿を止め、該当箇所と書き換え案を示す。

### STEP 3.2: 承認後に mask する

```bash
python3 scripts/scan_personal.py --mask --allow-file <除外ファイル> [PATH ...]
python3 scripts/scan_personal.py --stdin --mask < body.md > body.masked.md
```

同じ値は同じ仮の値になり、テストデータの対応関係を保つ。Office 形式は mask できないので、元のアプリで書き換える。文脈で判定した値は手で書き換える。履歴の書き換えは `git filter-repo` などプロジェクトで決めた方法を使い、別の承認を得てから行う。

### STEP 3.3: 再検出する

STEP 2.1 を再実行し、残りが無いことを調べる。
