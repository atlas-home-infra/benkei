# Python

開発用依存として入れる。方式は `pip install`、`uv add --dev`、`poetry add --group dev` など、プロジェクトのものに従う。

| 種類 | 道具 | 実行例 |
| --- | --- | --- |
| 型 | `mypy --strict` または pyright | `mypy --strict <pkg>` / `pyright <pkg>` |
| 性質ベース | Hypothesis | `pytest` から実行 |
| ミューテーション | mutmut | `mutmut run` の後 `mutmut results` |
| 分岐カバレッジ | coverage.py | `coverage run --branch -m pytest` の後 `coverage report -m` |
| ファジング（任意） | Atheris | 入力の解析処理に限る |

## 差分だけに実行する

mutmut は差分を指定する機能を持たない。変更したファイルを `git diff --name-only <base>...HEAD -- '*.py'` で求め、そのモジュール名で `mutmut run "<module>*"` のように絞る。

## 性質ベーステストの書き方

```python
from hypothesis import given, strategies as st

@given(st.lists(st.integers()))
def test_sort_is_idempotent(xs):
    assert my_sort(my_sort(xs)) == my_sort(xs)
```

- 浮動小数点は `st.floats(allow_nan=False, allow_infinity=False, min_value=..., max_value=...)` で定義域を明示し、比較は `math.isclose` で許容誤差を指定する。
- 見つかった反例は `@example(...)` で固定する。
- 遅い場合は `@settings(max_examples=...)` を調整し、CI とローカルで値を変えるならプロファイルを使う。

## 注意

- mutmut は対象パスを `pyproject.toml` の `[tool.mutmut]` の設定で絞る。全体に掛けると時間がかかる。
- Windows では mutmut が動かない版がある。その場合は WSL か CI で実行し、未実施の理由として書く。
