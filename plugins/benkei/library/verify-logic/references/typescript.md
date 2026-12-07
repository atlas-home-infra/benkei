# TypeScript・JavaScript

開発用依存として入れる（`npm i -D`、`pnpm add -D` 等プロジェクトのパッケージマネージャーに従う）。

| 種類 | 道具 | 実行例 |
| --- | --- | --- |
| 型 | tsc（`strict: true`） | `npx tsc --noEmit` |
| 性質ベース | fast-check | Vitest・Jest から実行 |
| ミューテーション | StrykerJS | `npx stryker run` |
| 分岐カバレッジ | Vitest（v8）・Jest（istanbul） | `npx vitest run --coverage` |

## 性質ベーステストの書き方

```ts
import fc from "fast-check";
import { test } from "vitest";

test("decode is the inverse of encode", () => {
  fc.assert(fc.property(fc.string(), (s) => decode(encode(s)) === s));
});
```

- 見つかった反例は、失敗時に表示される `seed`・`path` で再現し、通常のテストとして固定する。
- `number` の演算は `fc.double({ noNaN: true, min, max })` で定義域を明示し、許容誤差で比較する。
- JavaScript のみのプロジェクトでは、型の代わりに ESLint の検査と JSDoc の型注釈（`// @ts-check`）を使う。

## 注意

- Stryker は `stryker.config.*` の `mutate` で対象を絞り、テストランナーのプラグイン（vitest・jest）を合わせる。
