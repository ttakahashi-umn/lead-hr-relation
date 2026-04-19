# 技術設計: deal-role-assignments

## Overview

**Purpose**: ログインユーザーにスコープされた商談について、標準5役割ごとのアサイン（担当者 0〜n 名）を一覧で把握できる機能を提供する。

**Users**: 認証済みの社内ユーザーが、自分に関係する商談の担当構成を確認するワークフローで利用する。

**Impact**: **レイヤードアーキテクチャ**と **DDD（ドメイン中心）** に基づき、**Python 3.14 + FastAPI** のバックエンド、**Neo4j** を永続化・クエリの中核とし、フロントエンドは API を呼ぶ薄いクライアントとして分離する。既存の Next.js 単体案は破棄する。

### Goals

- **依存方向の遵守**: ドメインはインフラに依存しない。アプリケーションはドメインのユースケースのみ組み立てる。プレゼンテーションは入出力と検証に限定する。
- サーバ側で「自分にスコープされた商談」のみを **Neo4j 上のグラフ走査**で解決し、API 応答に載せる（改ざん耐性）。
- 商談ごとに標準5役割の列を固定表示し、未割当・複数名を要件どおり表現する。
- 読み込み・エラー・空一覧をユーザーが誤解しない UX で扱う。

### Non-Goals

- 商談・アサインの編集、CRM 本番接続、マネージャー横断ビュー、標準外ロール列の追加。
- 商談パイプライン「状態」を主画面の必須要素とすること（併記する場合は導線維持のみ）。
- Neo4j 以外の主ストアへの二重書き（検証フェーズでは Neo4j のみを真実とする）。

## Boundary Commitments

### This Spec Owns

- **ドメイン層**: 商談・担当・標準5役割のモデルと不変条件、`DealRepository`（ポート）の契約。
- **アプリケーション層**: `ListScopedDeals` ユースケース（認証済みユーザー ID を受け取り、スコープ済み `Deal` 集合を返す）。
- **インフラ層**: **Neo4j** への接続、Cypher による読み取り実装、ドライバライフサイクル管理。
- **プレゼンテーション層**: FastAPI ルーター、OpenAPI／Pydantic による **API DTO**（ドメインオブジェクトの投影）。
- **フロントエンド**: 一覧・空・エラー・読み込み、スコープ説明への導線（API 呼び出しのみ）。
- **スコープ説明**への参照導線（文言本体は運用ドキュメントまたは静的コンテンツに委譲可能）。

### Out of Boundary

- IdP／CRM のプロダクト固有コネクタ実装、同期スケジュール、監査ログ基盤。
- 役職名と5区分の運用マッピング表の**運用オーナーシップ**（参照 URL の提示まで）。
- 本番インフラ（K8s オペレーション、WAF）の詳細設計。

### Allowed Dependencies

- **Python 3.14**、**FastAPI**、**Pydantic v2**、**Neo4j Python Driver**（公式ドライバ。バージョンは実装時にロック）。
- **フロント**: TypeScript + **Vite + React**（一覧 UI。SSR 必須ではない）。
- **将来**: CRM 連携は **防腐層（Anticorruption Layer）**（インフラの別アダプタ）または同期ジョブとして追加。

### Revalidation Triggers

- Neo4j の **ノード／リレーションラベル・プロパティスキーマ**の変更。
- `Deal`／`Assignment` の JSON 契約や `StandardRole` 列挙の変更。
- 「自分にスコープされた商談」の **グラフ上の定義**の変更（セキュリティ影響）。
- 認証方式の変更（セッション → JWT 等）。

## Architecture

### Existing Architecture Analysis

該当なし（グリーンフィールド）。以前案とした Next.js 単体構成は、本変更により **採用しない**。

### Architecture Pattern & Boundary Map

**Architecture Integration**:

- **パターン**: **レイヤードアーキテクチャ**（presentation → application → domain ← infrastructure）。
- **DDD**: 集約 `Deal`（読み取りモデルとしての Deal ビュー）、値オブジェクト `StandardRole`、エンティティ／VO としての `PersonRef`、リポジトリは **ドメインが定義するポート**、Neo4j は **アダプタ**。
- **境界ルール**:
  - `domain` パッケージは **Neo4j・FastAPI・Pydantic API スキーマに import しない**。
  - `application` は `domain` のみ import し、具象リポジトリは **インターフェース越し**（DI）。
  - `infrastructure` は `domain` のポートを実装し、Cypher を内包する。
  - `presentation` はユースケースを呼び、**API DTO への変換**のみ行う（ドメインをそのまま JSON 化してもよいが、フィールド名の安定化のため DTO を推奨）。

```mermaid
flowchart TB
  subgraph presentation [Presentation Layer]
    API[FastAPI routers]
    DTO[Pydantic API schemas]
  end
  subgraph application [Application Layer]
    UC[ListScopedDealsUseCase]
  end
  subgraph domain [Domain Layer]
    DM[Deal / PersonRef / StandardRole]
    PORT[DealRepository protocol]
  end
  subgraph infrastructure [Infrastructure Layer]
    NEO[Neo4jDealRepository]
    DRV[Neo4j Driver / Session]
  end
  subgraph graph [Neo4j Graph]
    N1[(:Deal)]
    N2[(:Person)]
    R[[:ASSIGNED_TO role]]
  end
  API --> DTO
  API --> UC
  UC --> DM
  UC --> PORT
  NEO -.->|implements| PORT
  NEO --> DRV
  DRV --> graph
```

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Frontend | Vite + React + TypeScript（strict） | 一覧・loading・error・空状態・スコープヘルプ導線 | `frontend/` |
| Backend | **Python 3.14** + **FastAPI** + Pydantic v2 | REST API、DI、例外→HTTP マッピング | `backend/` |
| Data | **Neo4j**（必須） | 商談・人物・役割付きアサインの永続化とスコープクエリ | ローカルは Docker / Neo4j Aura 等は実装タスクで選択 |
| Messaging / Events | なし | — | 本スペック対象外 |
| Infrastructure / Runtime | uv / pip で依存管理、ASGI（Uvicorn 等） | API プロセス | バージョンは実装時に固定 |

## File Structure Plan

### Directory Structure

```
.
├── backend/
│   ├── pyproject.toml
│   ├── README.md
│   └── src/
│       └── lead_hr_relation/
│           ├── main.py                    # FastAPI アプリ生成・ルータ登録
│           ├── presentation/
│           │   ├── api/
│           │   │   ├── deps.py            # get_current_user, get_deal_repository
│           │   │   └── routers/
│           │   │       └── deals.py       # GET /deals
│           │   └── schemas/
│           │       └── deals.py           # API 応答用 Pydantic（DealRead 等）
│           ├── application/
│           │   └── use_cases/
│           │       └── list_scoped_deals.py
│           ├── domain/
│           │   ├── model/
│           │   │   ├── deal.py            # Deal 集約（読み取り）
│           │   │   ├── person_ref.py
│           │   │   └── role.py            # StandardRole + 日本語ラベル
│           │   └── repositories/
│           │       └── deal_repository.py # Protocol / ABC
│           └── infrastructure/
│               └── persistence/
│                   └── neo4j/
│                       ├── config.py        # URI, 認証は環境変数参照のみ
│                       ├── session_factory.py
│                       └── deal_repository_neo4j.py
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   └── src/
│       ├── api/
│       │   └── dealsClient.ts             # GET /deals
│       ├── pages/
│       │   └── DealsPage.tsx
│       └── components/
│           └── deals/
│               ├── DealList.tsx
│               ├── DealRow.tsx
│               ├── RoleAssignmentsGrid.tsx
│               ├── EmptyDealsState.tsx
│               ├── ErrorRetryPanel.tsx
│               └── ScopeHelpLink.tsx
├── docker-compose.yml                     # Neo4j 開発用（任意だが推奨）
└── docs/
    └── scope-help.md                      # 要件 1.3 用の説明（静的）
```

### Modified Files

- 実装着手時にルート `README.md`、`.kiro/steering/tech.md` / `structure.md` を起動手順に合わせて更新する。

## System Flows

### 商談一覧の取得（認証済み）

```mermaid
sequenceDiagram
  participant U as User
  participant FE as React DealsPage
  participant API as FastAPI /deals
  participant UC as ListScopedDealsUseCase
  participant REPO as Neo4jDealRepository
  participant DB as Neo4j

  U->>FE: 一覧を開く
  FE->>API: GET /deals（認証ヘッダ／Cookie）
  alt 未認証
    API-->>FE: 401
    FE-->>U: ログイン誘導（要件 1.1）
  else 認証済み
    API->>UC: execute(current_user_id)
    UC->>REPO: find_deals_for_user(user_id)
    REPO->>DB: Cypher（スコープ + アサイン取得）
    DB-->>REPO: レコード
    REPO-->>UC: list of Deal
    UC-->>API: Deal ドメインオブジェクト列
    API-->>FE: 200 JSON
    FE-->>U: 5 役割グリッド表示
  end
```

### スコープ判定（Neo4j）

**MVP 定義（調整可）**: ログインユーザーに対応する `Person` ノードが、商談 `Deal` に対して **`ASSIGNED_TO` リレーション（任意の `role`）を 1 本以上持つ**商談を「自分にスコープされた商談」とする。

```cypher
MATCH (me:Person {id: $user_id})-[:ASSIGNED_TO]->(d:Deal)
RETURN DISTINCT d
```

役割ごとの担当者列は、同一 `d` に対して `MATCH (p:Person)-[a:ASSIGNED_TO]->(d)` を集約し `a.role` でグルーピングする（詳細は `deal_repository_neo4j.py` に実装として閉じる）。

### データ取得失敗と再試行

フロントは `DealsPage` で `loading` / `error` 状態を保持し、**再試行**で `GET /deals` を再実行する（要件 4.2）。バックエンドは **500** 時に機微を含まない本文テンプレを返す（要件 4.3）。

## Requirements Traceability

| ID | Summary | Components / 箇所 | Interfaces | Flows |
|----|---------|-------------------|--------------|--------|
| 1.1 | 未認証で商談非表示 | `routers/deals.py` + `deps.get_current_user`、`DealsPage` | `401` | シーケンス |
| 1.2 | スコープ済みのみ | `list_scoped_deals.py`、`deal_repository_neo4j.py` | `DealRepository.find_deals_for_user` | Cypher スコープ |
| 1.3 | スコープ説明導線 | `ScopeHelpLink.tsx` → 静的 `docs/scope-help.md` または `/help` ルート | — | — |
| 2.1 | 1 件以上は一覧 | `DealsPage`, `DealList.tsx` | `GET /deals` | メインシーケンス |
| 2.2 | 商談識別子 | `DealRow.tsx`, `domain/model/deal.py` | `Deal.title` 等 | — |
| 2.3 | 0 件明示 | `EmptyDealsState.tsx` | 空配列応答 | — |
| 3.1–3.5 | 5 役割表示・複数・未割当・ラベル制約 | `RoleAssignmentsGrid.tsx`, `domain/model/role.py` | `StandardRole` | — |
| 4.1 | 読み込み中 | `DealsPage` の `isLoading` | — | — |
| 4.2 | 失敗と再試行 | `ErrorRetryPanel.tsx` | — | — |
| 4.3 | 機微非表示 | FastAPI 例外ハンドラ + FE 文言 | — | — |
| 5.1 | 状態を必須にしない | 一覧列からパイプラインを除外 | — | — |
| 5.2 | 併記時も導線維持 | `DealRow` 内でアサインを主ブロックに | — | — |

## Components and Interfaces

### サマリー

| Component | Layer | Intent | Req Coverage |
|-----------|-------|--------|--------------|
| `routers/deals.py` | presentation | HTTP 入出力 | 1.x, 2.x, 4.x |
| `list_scoped_deals.py` | application | ユースケースオーケストレーション | 1.2, 2.1 |
| `domain/model/*` | domain | 不変条件・語彙 | 3.x |
| `DealRepository` | domain port | 永続化抽象 | 1.2, 2.x |
| `deal_repository_neo4j.py` | infrastructure | Cypher + ドライバ | 全データ経路 |

### Domain Layer

#### StandardRole / Deal（`domain/model/`）

| Field | Detail |
|-------|--------|
| Intent | 5 役割列挙と日本語表示名、商談行の読み取りモデル。 |
| Requirements | 3.1, 3.5 |

- `StandardRole`: `Literal` または `StrEnum` で 5 値固定。`ROLE_LABELS` はドメイン定数として単一ソースとする。
- `Deal`: `id`, `title`, `assignments: Mapping[StandardRole, tuple[PersonRef, ...]]`（不変）。ファクトリで常に 5 キーを揃える。

#### DealRepository（ポート）

```python
# domain/repositories/deal_repository.py（概念）
from typing import Protocol
from lead_hr_relation.domain.model.deal import Deal

class DealRepository(Protocol):
    def find_deals_for_user(self, user_id: str) -> list[Deal]: ...
```

- **Preconditions**: `user_id` は認証済みコンテキストからのみ渡す。
- **Postconditions**: 返却各 `Deal` はスコープ定義を満たす。
- **Invariants**: `assignments` は全 `StandardRole` キーを持つ（未割当は空タプル）。

### Application Layer

#### ListScopedDealsUseCase

| Field | Detail |
|-------|--------|
| Intent | 認可済み ID を受け取り、リポジトリから `Deal` 列を返す。 |
| Requirements | 1.2, 2.1, 2.3 |

### Infrastructure Layer

#### Neo4jDealRepository

| Field | Detail |
|-------|--------|
| Intent | ポートの Neo4j 実装。Cypher は **読み取り** のみ（本スペック）。 |
| Requirements | 1.2, 2.1, 3.x |

**グラフ物理モデル（MVP）**

| 要素 | ラベル / 型 | 主なプロパティ |
|------|--------------|----------------|
| ノード | `:Deal` | `id`（一意）, `title` |
| ノード | `:Person` | `id`（ログイン ID と対応）, `display_name` |
| リレーション | `[:ASSIGNED_TO]` | `role` ∈ `StandardRole` のストア値 |

同一 `(Person, Deal)` に複数役割は **別リレーション**、同一役割複数人は **同一 `role` で複数リレーション**として表現する。

### Presentation Layer

#### GET /deals（FastAPI）

| Method | Endpoint | Request | Response | Errors |
|--------|----------|---------|----------|--------|
| GET | `/deals` | 認証 Cookie または `Authorization` | `200` + `DealRead[]` | `401`, `500`（機微なし） |

`DealRead` は API スキーマ。ドメイン `Deal` からマッピング関数で生成する。

## Data Models

### Domain Model

- **Deal（読み取り集約根）**: 識別子、タイトル、役割→担当者のマッピング。ビジネスルール「常に 5 キー」をドメイン側で強制。
- **PersonRef**: 表示用の識別子と表示名。
- **ドメインイベント**: 本スペックでは生成しない（読み取りのみ）。

### Logical Data Model（Neo4j 上の解釈）

- `(:Person)-[:ASSIGNED_TO {role}]->(:Deal)` の多対多に近い構造。`role` はドメイン `StandardRole` と 1:1 対応するストア値。

### Physical Data Model（Neo4j）

- **制約**: `Deal(id)`、`Person(id)` にユニーク制約を付与（実装タスク）。
- **インデックス**: スコープクエリの起点 `Person(id)` に索引。

シード用 Cypher は `infrastructure` または `scripts/seed.cypher` に置き、開発手順に含める（詳細はタスク化）。

### Data Contracts & Integration

- **JSON**: `DealRead` の配列。フィールド名は `camelCase` または `snake_case` のいずれかに **API 全体で統一**（OpenAPI で固定）。

## Error Handling

### Error Strategy

- **認証**: `deps.get_current_user` が失敗時は `401`。
- **Neo4j 障害**: インフラ層で例外を境界化し、プレゼンテーションで **汎用メッセージ**の `500` に変換（スタック・クエリ文字列をクライアントに返さない）。
- **空**: `200` + `[]` とし、フロントで空状態（要件 2.3）。

### Error Categories and Responses

| 種別 | 応答 |
|------|------|
| 4xx 未認証 | `401` + FE でログインへ |
| 5xx | `500` + FE で再試行 |

### Monitoring

構造化ログ（`user_id` はマスク方針に従う）、`deal.list` の成否。Neo4j クエリ遅延はメトリクス化を推奨（実装タスク）。

## Testing Strategy

### Unit Tests（pytest）

1. `StandardRole` と `ROLE_LABELS` の完全性（全キー存在）。
2. `Deal` ファクトリが常に 5 役割キーを生成すること。
3. `ListScopedDealsUseCase` がリポジトリを正しく呼ぶこと（モック `DealRepository`）。
4. API スキーマへのマッピングがドメイン不変条件を壊さないこと。

### Integration Tests

1. **Testcontainers Neo4j** または CI 用 Neo4j に対し、`Neo4jDealRepository` がシード済みグラフから期待どおり `Deal` を返す。
2. `GET /deals` が認証ヘッダ付きで `200`、欠如で `401`。
3. Neo4j 切断時に `500` かつレスポンス本文に内部例外文字列が含まれないこと。

### E2E / UI Tests（Playwright 等）

1. 未認証で一覧 API が 401 → UI がログイン誘導（要件 1.1）。
2. 認証後、5 列表示（要件 3.1）。
3. 空グラフで空状態（要件 2.3）。
4. API エラー時の再試行（要件 4.2）。

## Security Considerations

- **Neo4j 認証**: URI／ユーザー／パスワードは環境変数。設計書に値を書かない。
- **認可**: スコープは **必ずサーバ**（ユースケース + Cypher）で強制。クエリにクライアント由来の任意 `user_id` を直結させない（常にトークンから解決した ID のみ）。
- **エラー応答**: 要件 4.3 遵守。

## Supporting References

- Neo4j Python Driver 公式ドキュメント（セッション／トランザクション）。
- FastAPI Depends（DI）パターン。
