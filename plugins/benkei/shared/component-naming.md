# コンポーネントの責務と命名

先に製品の主要な振る舞いを並べ、担当する部品、所有する状態、入出力、依存先を対応づける。一覧や図では、同じ階層の部品同士を並べ、内部の処理はその部品の内訳に置く。

既存の命名規約と、利用者や設計で使う用語を優先する。新しく名付けるときは、対象と役割が伝わる名前を使う。たとえば注文を確定する部品は `order-confirmation`、外部の在庫 API への接続を担当する部品は `inventory-api-connector` とする。大文字小文字と区切り文字は言語やリポジトリの規約に揃える。

## 役割を表す語

| 語 | 使う場面 | 名前の例 |
| --- | --- | --- |
| domain | 業務や計算の規則、不変条件、用語を扱う。ドメインが明確ならその名前を使う。 | `orders`、`heat-transfer` |
| application / use case | 入力を受け、ドメインの判断や外部操作を一つの目的に沿って進める。 | `place-order`、`run-simulation` |
| port | アプリケーションと外部の間で、提供する操作や必要とする操作の契約を表す。 | `order-store`、`weather-data-source` |
| adapter | ポートや内部の契約を、HTTP・SQL・ファイルなどの外部形式に合わせる。 | `http-order-adapter`、`csv-result-adapter` |
| connector / client | 特定の外部サービスや装置への接続・通信を扱う。呼び出し単位なら client、接続の設定や管理が主なら connector が候補になる。 | `inventory-api-client`、`sensor-connector` |
| repository | ドメインの対象を検索・取得・保存する契約や実装を表す。 | `order-repository` |
| controller / handler | 入口で要求やイベントを受け、対応する操作を呼び出す。 | `checkout-controller`、`order-created-handler` |
| worker / scheduler | worker は処理を実行し、scheduler は実行時刻や順序を決める。 | `report-worker`、`job-scheduler` |
| engine / solver | engine は実行規則を進め、solver は数値問題や最適化問題を解く。 | `event-engine`、`thermal-solver` |

たとえば在庫 API の adapter はアプリケーションが使う在庫契約に応答を変換し、connector は外部 API との通信を扱う。小さな連携では一つの部品にまとめ、主な責務が伝わる名前を選ぶ。Ports and Adapters を採用する場合は、どの部品がどのポートを使うかも示す。 [Ports and Adapters](https://alistair.cockburn.us/hexagonal-architecture)

## 製品別の構成例

各行は一つの製品で並べる部品の例。該当する責務だけを採用し、採用した構成で依存方向を確認する。

| 製品・用途 | 同じ階層に置く部品の例 |
| --- | --- |
| Web アプリ | `storefront-web`（画面）、`orders-api`（注文操作の入口）、`order-processing`（注文処理）、`payment-integration`（決済連携） |
| シミュレーション | `model-input`（条件の読込）、`mesh-generator`（離散化）、`thermal-solver`（求解）、`result-export`（結果の出力） |
| データパイプライン | `event-ingestion`（取込）、`schema-validation`（検証）、`event-transformation`（変換）、`warehouse-load`（格納） |
| 機械学習 | `feature-preparation`（特徴量）、`model-training`（学習）、`model-evaluation`（評価）、`model-serving`（推論提供） |
| CLI・開発ツール | `command-handling`（引数と操作の解決）、`task-execution`（実行）、`result-formatting`（表示） |
| ライブラリ・SDK | `request-builder`（要求の構築）、`http-transport`（送受信）、`response-decoder`（応答データの変換） |
| デスクトップ・モバイル | `editor-ui`（画面と操作）、`document-editing`（編集）、`local-storage`（端末保存）、`document-sync`（同期） |
| イベント駆動サービス・バッチ | `job-dispatch`（配送）、`job-processing`（実行）、`result-storage`（結果保存）、`retry-scheduling`（再実行の調整） |
| IoT・組み込み | `sensor-input`（測定）、`control-loop`（制御）、`actuator-output`（駆動）、`telemetry-export`（観測値の送信） |
| インフラ・運用基盤 | `network-provisioning`（接続基盤）、`runtime-provisioning`（実行基盤）、`service-deployment`（配備）、`observability`（可観測性） |
| ゲーム | `input-handling`（操作入力）、`game-rules`（進行と判定）、`world-rendering`（描画）、`save-storage`（保存） |
