# Implementation Plan

## Implementation Notes

- ドメイン層は Neo4j・FastAPI に **import 依存しない**。ユースケースはポート越しにリポジトリを受け取る。
- 認証は MVP では開発用スタブでよいが、**本番ユーザー ID をクエリに直結**させ、クライアント任意の `user_id` は受け付けない。
- OpenAPI のフィールド命名（`camelCase` / `snake_case`）は実装で一貫させ、`DealRead` とフロント型を揃える。
- MVP では API JSON を **snake_case**（`display_name`）で統一し、フロント型と一致させた。

## Tasks

- [x] 1. 開発基盤（リポジトリ構成と実行環境）
- [x] 1.1 Neo4j ローカル実行環境の用意
  - `docker-compose.yml`（または同等）で Neo4j が開発者マシン上で起動し、`bolt` 接続が確認できる。
  - 接続 URI・ユーザー・パスワードは環境変数で渡し、リポジトリに秘密値をコミットしない。
  - 完了の目安: `docker compose up` 後に Neo4j Browser またはドライバワンライナーで疎通成功。
  - _Requirements: 2.1_
- [x] 1.2 バックエンド Python パッケージと FastAPI 骨格 (P)
  - `backend/` に `pyproject.toml`、パッケージ `lead_hr_relation`、`main.py` で FastAPI アプリが生成され、ヘルス用エンドポイントが 200 を返す。
  - Python 3.14 を前提にし、未入手環境向けのフォールバック方針を README に一文記す。
  - 完了の目安: `uvicorn`（または同等）でプロセスが起動し、OpenAPI `/docs` が表示される。
  - _Requirements: 4.2_
  - _Boundary: Backend package, FastAPI app_
- [x] 1.3 フロントエンド Vite + React + TypeScript 骨格 (P)
  - `frontend/` で `npm run dev` が通り、厳密な `tsconfig` が有効な状態になる。
  - API ベース URLは環境変数（例: `VITE_API_BASE_URL`）から読む前提を README に記す。
  - 完了の目安: ブラウザで開発サーバのトップが表示される。
  - _Requirements: 4.1_
  - _Boundary: Frontend shell_

- [x] 2. ドメインモデルとリポジトリポート
- [x] 2.1 商談・担当・標準5役割のモデルと不変条件
  - `StandardRole` を列挙固定し、日本語表示名マップが単一ソースとして参照できる。
  - `Deal` が常に5役割キーを持ち、未割当は空集合で表現されるファクトリまたは生成規則がテストで検証できる。
  - `PersonRef` が表示に必要な識別子を保持する。
  - 完了の目安: ドメイン単体テストが緑で、リポジトリポートの戻り型として `Deal` が使える。
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  - _Depends: 1.2_
  - _Boundary: Domain Layer_

- [x] 3. Neo4j スキーマとリポジトリ実装
- [x] 3.1 グラフ制約とシード用 Cypher
  - `Deal` / `Person` の一意キー制約（または同等）が定義され、開発用シードが再現可能に投入できる。
  - `ASSIGNED_TO` に `role` プロパティが載り、設計書のスコープ用パターンに沿ったサンプルグラフが構築できる。
  - 完了の目安: シード実行後に Cypher で件数・リレーションが期待どおり確認できる。
  - _Requirements: 2.1, 2.2_
  - _Boundary: Neo4j graph schema_
- [x] 3.2 ドライバセッションと接続設定
  - 環境変数から URI／認証を読み、セッション取得とクローズがライフサイクル管理される。
  - 完了の目安: アプリから読み取りトランザクションが成功し、接続失敗時にドメインへ内部例外が漏れない境界が用意される。
  - _Requirements: 4.2_
  - _Depends: 1.1, 3.1_
  - _Boundary: Neo4j session factory_
- [x] 3.3 Neo4j 上の DealRepository 実装
  - ログインユーザーにスコープされた `Deal` のみを Cypher で取得し、5役割ごとの担当者集合をドメイン `Deal` にマッピングする。
  - 同一役割複数人・未割当がクエリ結果から正しく復元される。
  - 完了の目安: シード済み DB に対し、ユースケース経由または直接呼び出しで期待件数・期待アサインが得られる。
  - _Requirements: 1.2, 2.1, 2.2, 3.1, 3.2, 3.3, 3.4_
  - _Depends: 2.1, 3.1, 3.2_
  - _Boundary: Neo4jDealRepository_

- [x] 4. アプリケーション層ユースケース
- [x] 4.1 スコープ済み商談一覧ユースケース
  - 認証済みユーザー ID を入力として `DealRepository` を呼び、空リストも正常系として返す。
  - 未認証や不正コンテキストの扱い方がドキュメント化され、呼び出し側と整合する。
  - 完了の目安: モックリポジトリを差し替えた単体テストで、スコープ呼び出し回数と戻り値が検証できる。
  - _Requirements: 1.2, 2.1, 2.3_
  - _Depends: 2.1, 3.3_
  - _Boundary: ListScopedDealsUseCase_

- [x] 5. FastAPI プレゼンテーション（DTO・DI・HTTP）
- [x] 5.1 API 応答スキーマとドメイン変換
  - `DealRead` 等の Pydantic モデルが OpenAPI に現れ、ドメイン `Deal` から決定的に変換される。
  - JSON フィールド命名規則がフロントと一致する。
  - 完了の目安: `/docs` のスキーマがレビュー可能で、サンプル応答が要件のフィールドを満たす。
  - _Requirements: 2.2, 3.1, 3.2, 3.3, 3.4_
  - _Depends: 2.1, 4.1_
  - _Boundary: Presentation schemas_
- [x] 5.2 認証依存とリポジトリ DI
  - `get_current_user` が未認証で失敗し、テストで `401` 経路を再現できる（MVP はスタブ可）。
  - `get_deal_repository` がインフラ実装を注入し、ルータは具象を import しない。
  - 完了の目安: FastAPI `Depends` の単体／API テストが緑。
  - _Requirements: 1.1, 1.2_
  - _Depends: 3.2, 3.3, 4.1_
  - _Boundary: Presentation deps_
- [x] 5.3 GET /deals ルータと例外ハンドリング
  - 認証成功時に 200 と配列、未認証に 401、インフラ失敗に機微を含まない 500 本文が返る。
  - 完了の目安: `httpx` 等で 200/401/500 の振る舞いが自動テストに記録されている。
  - _Requirements: 1.1, 1.2, 4.2, 4.3_
  - _Depends: 5.1, 5.2_
  - _Boundary: FastAPI routers_

- [x] 6. フロントエンド一覧 UI
- [x] 6.1 API クライアントと型
  - `GET /deals` を呼び出し、レスポンスを一覧表示用の型にパースする。
  - 完了の目安: モックサーバまたは実 API に対し、型安全に JSON が取り込める。
  - _Requirements: 2.1, 4.1_
  - _Depends: 5.3_
  - _Boundary: Frontend API client_
- [x] 6.2 一覧ページの読み込み・空・エラー・再試行
  - 取得中にユーザーが待機中と分かる表示が出る。0 件時は空状態メッセージが誤解なく表示される。
  - 失敗時にエラー文言と再試行・離脱の導線があり、再試行後も内部詳細が画面に出ない。
  - 完了の目安: ネットワークエラーを模したテストまたは手順書で UI 状態が確認できる。
  - _Requirements: 2.1, 2.3, 4.1, 4.2, 4.3_
  - _Depends: 6.1_
  - _Boundary: DealsPage_
- [x] 6.3 商談行と5役割グリッド
  - 各行に商談識別子が表示され、5役割それぞれに担当者または未割当が視覚的に区別される。
  - 標準外の役割ラベル列が追加されない。複数担当は同一セル内で区別できる。
  - パイプライン等の進行状態は主列として置かず、将来併記してもアサインが主ブロックに残るレイアウト方針に従う。
  - 完了の目安: スナップショットまたは Story で5列＋識別子が常に確認できる。
  - _Requirements: 2.2, 3.1, 3.2, 3.3, 3.4, 3.5, 5.1, 5.2_
  - _Depends: 6.2_
  - _Boundary: DealList, DealRow, RoleAssignmentsGrid_

- [x] 7. スコープ説明の参照導線
- [x] 7.1 静的説明とヘルプリンク
  - 画面上から「自分にスコープされた商談」の意味が追えるページまたはセクションに到達できる。
  - ルール詳細は運用側に委ねつつ、ユーザーが誤解しない導入文が表示される。
  - 完了の目安: 未ログイン／ログイン後の両方でリンク到達性が確認できる。
  - _Requirements: 1.3_
  - _Depends: 1.3, 6.2_
  - _Boundary: ScopeHelpLink, static help content_

- [x] 8. 横串統合（CORS・起動手順）
- [x] 8.1 フロントと API の連携設定と README
  - 開発時 CORS またはプロキシのいずれかでブラウザから API が呼べる。
  - ルート README に「Neo4j 起動 → バックエンド → フロント → シード」の順が再現可能に書かれる。
  - 完了の目安: 新規クローンの開発者が手順どおりに一覧画面まで到達できる（手動スモークで確認）。
  - _Requirements: 2.1, 4.1_
  - _Depends: 1.2, 1.3, 5.3, 6.3, 7.1_
  - _Boundary: Cross-cutting dev experience_

- [x] 9. 自動テストと回帰
- [x] 9.1 ドメイン単体テスト
  - 5役割キー維持、ラベルマップ完全性、未割当表現が回帰テストに含まれる。
  - 完了の目安: CI またはローカルで `pytest` のドメイン系が緑。
  - _Requirements: 3.1, 3.5_
  - _Depends: 2.1_
  - _Boundary: Domain tests_
- [x] 9.2 Neo4j 結合テスト (P)
  - Testcontainers 等でリポジトリ実装がシード済みグラフから期待結果を返す。
  - 完了の目安: CI またはローカルで Neo4j 依存テストが緑（スキップ条件が README に記載されていても可）。
  - _Requirements: 1.2, 2.1, 2.2, 3.2, 3.3, 3.4_
  - _Depends: 3.3_
  - _Boundary: Neo4jDealRepository integration_
- [x] 9.3 API 契約テスト (P)
  - 認証ヘッダ有無で 200/401、エラー時本文にスタックが含まれないことを検証する。
  - 完了の目安: `httpx` + FastAPI Test Client で緑。
  - _Requirements: 1.1, 1.2, 4.2, 4.3_
  - _Depends: 5.3_
  - _Boundary: API tests_
- [x] 9.4 クリティカル UI パス
  - ログイン後の一覧、空状態、エラー再試行、スコープヘルプ到達が自動またはチェックリストで検証される。
  - 完了の目安: Playwright 等の E2E、または同等の記録付き手動テンプレがリポジトリに存在する。
  - _Requirements: 1.1, 2.1, 2.3, 4.1, 4.2, 5.1_
  - _Depends: 6.3, 7.1, 8.1_
  - _Boundary: E2E / UI verification_

## Task graph sanity

- **PASS**: 依存は上から下へ一貫。Neo4j 前にドメインを固定。認証・CORS・テストが末尾で穴埋めされない。
