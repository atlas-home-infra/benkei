# TypeScript・JavaScript

開発用依存として入れる。コマンドは `npm i -D` か `pnpm add -D` のうち、プロジェクトのパッケージマネージャーのものに従う。

| 種類 | 道具 | 実行例 |
| --- | --- | --- |
| 型 | `tsc` の `strict: true` | `npx tsc --noEmit` |
| 性質ベース | fast-check | Vitest・Jest から実行 |
| ミューテーション | StrykerJS | `npx stryker run` |
| 分岐カバレッジ | Vitest の v8・Jest の istanbul | `npx vitest run --coverage` |

## 差分だけに実行する

- 変更したファイルを `git diff --name-only <base>...HEAD -- '*.ts'` で求め、`npx stryker run --mutate <file1>,<file2>` に渡す。
- 前回の結果との差分だけを実行するなら `npx stryker run --incremental`。結果は `reports/stryker-incremental.json` に保存されるので、CI ではこのファイルをキャッシュして次回に渡す。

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
- JavaScript のみのプロジェクトでは、型の代わりに ESLint の検査と `// @ts-check` の JSDoc の型注釈を使う。

## 注意

- Stryker は `stryker.config.*` の `mutate` で対象を絞り、テストランナーのvitest・jest のプラグインを合わせる。
