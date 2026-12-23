# C#

ツールは `dotnet tool install` でローカルツールとして入れ、パッケージは `dotnet add package` でテストプロジェクトに加える。

| 種類 | 道具 | 実行例 |
| --- | --- | --- |
| 型・静的検査 | nullable 参照型・.NET アナライザー | `<Nullable>enable</Nullable>` と `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` で `dotnet build` |
| 性質ベース | FsCheck | xUnit・NUnit から実行 |
| ミューテーション | Stryker.NET | `dotnet stryker` |
| 分岐カバレッジ | coverlet | `dotnet test --collect:"XPlat Code Coverage"` |
| ファジング。任意 | SharpFuzz | 入力の解析処理に限る |

## 差分だけに実行する

`dotnet stryker --since:<base>` で、`<base>` からの変更に含まれる変異だけを報告する。
