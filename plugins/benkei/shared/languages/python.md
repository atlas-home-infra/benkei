# Python

プロジェクトの規約と設定を優先する。実行環境は[導入手順](../setup/README.md#python)を参照する。

## 検証コマンドの探し方

`pyproject.toml`（`[tool.*]`・依存グループ）、`pytest.ini`、`tox.ini`、`noxfile.py`、`setup.cfg`。ロックファイル（`uv.lock`・`poetry.lock`）に合う道具で実行する。対応する最低版は `requires-python` で調べる。

設定がない場合の最小の検査: `python3 -m compileall -q <ソースのディレクトリ>` と `python3 -m unittest`（Windows は `py -3`）。テストの実行件数を調べる。`unittest` は pytest 形式の関数テストを拾わず、src レイアウトでは import の設定が要る。

## 間違えやすい点

- 可変の既定引数は呼び出し間で共有される。
- クロージャはループ変数を実行時に参照する。
- 時刻はタイムゾーン付きで扱う。金額は `float` にしない。
- `except Exception` で握りつぶさない。`asyncio` では `CancelledError` を伝える。
- テキストの読み書きは `encoding` を指定する。
