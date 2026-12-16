# Java

依存とプラグインは Maven の `pom.xml` か Gradle の `build.gradle` に、プロジェクトの方式で加える。

| 種類 | 道具 | 実行例 |
| --- | --- | --- |
| 型・静的検査 | Error Prone・NullAway | コンパイル時に実行 |
| 性質ベース | jqwik | JUnit 5 から実行 |
| ミューテーション | PIT | `mvn org.pitest:pitest-maven:mutationCoverage` / Gradle は `gradle pitest` |
| 分岐カバレッジ | JaCoCo | `mvn jacoco:report`。分岐は Branches 列で見る |
| ファジング。任意 | Jazzer | JUnit 5 から実行 |

## 差分だけに実行する

PIT で git の差分に絞る機能は、有償の Arcmutate のプラグインが提供する。使わない場合は、変更したクラスを `-DtargetClasses=<class1>,<class2>` で指定する。
