# Java

プロジェクトの規約と設定を優先する。実行環境は[導入手順](../setup/README.md#言語の実行環境)を参照する。

## 検証コマンドの探し方

`pom.xml`、`build.gradle(.kts)`、wrapper（`mvnw`・`gradlew`）、対象の版の指定。wrapper があれば使う。

設定がない場合の最小の検査: `./mvnw verify` または `./gradlew check`（Windows は `mvnw.cmd`・`gradlew.bat`）。wrapper がなければ `mvn verify`・`gradle check`。`verify` は統合テストも実行し、外部の資源に接続することがある。

## 間違えやすい点

- `equals` と `hashCode` は一緒に定義する。参照の比較に `==` を使うのは同一性が目的の場合だけ。
- 資源は try-with-resources で閉じる。
- `InterruptedException` を捕まえたら割り込み状態を戻す。
- 金額は `BigDecimal` を文字列か整数から作る。
- 共有する可変状態は同期の方法を決める。
