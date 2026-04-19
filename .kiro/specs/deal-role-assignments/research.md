# Research & Design Decisions

## Summary

- **Feature**: `deal-role-assignments`
- **Discovery Scope**: Simple Addition（認証付き読み取り UI + 永続化ポート）
- **Key Findings（現行）**:
  - **レイヤードアーキテクチャ + DDD** でバックエンドを構成し、ドメインは Neo4j に依存しない。
  - バックエンドは **Python 3.14 + FastAPI**、永続化の検証は **Neo4j を必須**とする（商談・人物・役割付きアサインをグラフで表現）。
  - フロントは **Vite + React + TypeScript** とし、FastAPI の JSON API を呼ぶ（以前の Next.js 単体案は撤回）。

## アーキテクチャ改訂（2026-04-19）

- **Context**: ステークホルダー希望により、Next.js 単体 BFF 案から変更。
- **Selected Approach**:
  - **Backend**: Python 3.14、FastAPI、Pydantic v2、レイヤー分割（presentation / application / domain / infrastructure）。
  - **DDD**: 集約・値オブジェクト・リポジトリポートを `domain` に置き、`infrastructure.persistence.neo4j` が実装。
  - **Data**: Neo4j を主ストアとして検証（`(:Person)-[:ASSIGNED_TO {role}]->(:Deal)`）。
  - **Frontend**: Vite + React で要件 4 の UX を実装。
- **Implications**: `design.md` を全面更新。タスク未生成の場合は `/kiro-spec-tasks deal-role-assignments` の再実行を推奨。

## Research Log

### フレームワーク選定（バックエンド）

- **Context**: API、DI、型ヒント、非同期ドライバとの親和性。
- **Findings**: FastAPI は依存性注入と OpenAPI 生成が容易で、ユースケース単位のテストがしやすい。
- **Implications**: `presentation/api/deps.py` でリポジトリとユーザーを注入する。

### Neo4j を必須とする理由

- **Context**: 商談と複数人物の複数役割アサインは、グラフの **多対多 + リレーション属性** で素直に表現できる。
- **Findings**: RDB でも実現可能だが、本イテレーションでは **Neo4j 上のクエリ性能・モデル適合度を検証する**ことが目的に含まれる。
- **Implications**: インテグレーションテストに Neo4j（Testcontainers 等）を組み込む。モックリポジトリは単体テスト用に限定可。

### フロントエンド分離

- **Context**: バックエンドを DDD レイヤーで厳密化すると、UI を同一プロセスに詰め込む利点が相対的に小さい。
- **Findings**: Vite + React で API 契約（OpenAPI）に沿ったクライアントを生成または手書き可能。
- **Implications**: 開発時 CORS と認証トークン伝播を `design.md` に記載済み。

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| Next.js 単体（旧案） | App Router + Route Handlers | 単一デプロイ | DDD レイヤーと Python スタック希望と不一致 | **撤回** |
| FastAPI + Neo4j + 分離 FE（現行） | レイヤード + DDD + グラフ DB | 境界明確、Neo4j 検証可能 | 2 系統のビルド、CORS | **採用** |
| Django ORM + RDB | 管理画面込み | 慣れ | Neo4j 検証目的に合致しない | 却下 |

## Design Decisions

### Decision: 標準5役割の表現型

- **Context**: 要件 3.5。バックエンドは Python。
- **Selected Approach**: Python の `StrEnum` または `Literal` 相当 + `ROLE_LABELS: dict[StandardRole, str]` を **ドメイン層**に置く。
- **Trade-offs**: フロントは同一語彙を TypeScript の union で再定義するか、OpenAPI から生成して単一ソース化するかは実装タスクで選択。

### Decision: スコープ判定の配置

- **Selected Approach**: **アプリケーション層 + Neo4j クエリ**で一貫してスコープを強制。フロントは表示のみ。
- **Rationale**: 改ざん耐性（旧案と同じ）。

### Decision: Neo4j スキーマ（MVP）

- **Selected Approach**: `Deal` / `Person` ノード、`ASSIGNED_TO` リレーションに `role` プロパティ。
- **Follow-up**: 「自分にスコープ」の定義拡張（例: 閲覧権のみ）時は Cypher とドメインサービスを同期レビュー。

## Risks & Mitigations

- **Python 3.14 のランタイム可用性** — CI と本番イメージのバージョンを実装タスクで固定し、未提供環境では 3.13 への一時フォールバックを文書化する（プロジェクト方針で決定）。
- **Neo4j 運用コスト** — 開発は Docker、本番はマネージドサービス候補を比較（別タスク）。
- **ドメインと API DTO の二重定義** — マッピング関数を `presentation` に限定し、テストで不変条件を検証。

## References

- FastAPI: [Dependency Injection](https://fastapi.tiangolo.com/tutorial/dependencies/)
- Neo4j Python Driver マニュアル（セッション管理）
- Eric Evans — _Domain-Driven Design_（レイヤーと防腐層の概念）
