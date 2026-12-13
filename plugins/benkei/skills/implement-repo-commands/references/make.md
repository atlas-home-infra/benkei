# Make の記法

- ターゲット名は Make の慣習に従い、`<verb>-<resource>` の kebab-case にする。たとえば `dataset:list` は `list-dataset` にする。`:` はルールの区切りと衝突するため使わない。リポジトリ全体の操作はリソースを省き、`setup`・`check` とする。既存の Makefile に規約があれば、そちらを優先する。
- 公開ターゲットは `.PHONY` に宣言する。`make help` で一覧と説明を出せるようにする。
- オプションは変数で渡す。たとえば `make list-dataset FORMAT=json`。レシピで CLI の `--format "$(FORMAT)"` に接続し、許容値の検証は CLI 側で行う。
- レシピの先頭は Tab。標準出力に JSON だけを出す操作は、コマンドの echo を抑えるため行頭に `@` を付ける。
- 展開の検証は `make -n <target>`。
- Windows には標準で Make がない。導入できない環境が対象なら、Go Task を提案する。

[GNU Make マニュアル](https://www.gnu.org/software/make/manual/make.html)
