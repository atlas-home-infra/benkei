# Python

プロジェクトの規約と設定を優先する。実行環境は[導入手順](../setup/README.md#言語の実行環境)を参照する。

## 検証コマンドの探し方

`pyproject.toml`（`[tool.*]`・依存グループ）、`tox.ini`、`noxfile.py`、`setup.cfg`。ロックファイル（`uv.lock`・`poetry.lock`）に合う道具で実行する。対応する最低版は `requires-python` で調べる。

設定がない場合の最小の検査: `python -m compileall` と `python -m unittest`。Windows では `py -3`。

## 間違えやすい点

- 可変の既定引数は呼び出し間で共有される。
- クロージャはループ変数を実行時に参照する。
- 時刻はタイムゾーン付きで扱う。金額は `float` にしない。
- `except Exception` で握りつぶさない。`asyncio` では `CancelledError` を伝える。
- テキストの読み書きは `encoding` を指定する。
