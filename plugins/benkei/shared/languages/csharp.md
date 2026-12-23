# C#

プロジェクトの規約と設定を優先する。実行環境は[導入手順](../setup/README.md#言語の実行環境)を参照する。

## 検証コマンドの探し方

`*.sln`・`*.slnx`、`*.csproj`、`Directory.Build.props`、`global.json`、`.editorconfig`。

設定がない場合の最小の検査: `dotnet format --verify-no-changes`、`dotnet build`、`dotnet test`。

## 間違えやすい点

- `async void` はイベントハンドラーだけにする。`.Result`・`.Wait()` はデッドロックの原因になる。
- `IDisposable` は `using` で閉じる。
- `CancellationToken` を呼び出し先へ渡す。
- nullable 参照型の警告を `!` で消さない。
- `IEnumerable` は列挙のたびに再実行されることがある。
