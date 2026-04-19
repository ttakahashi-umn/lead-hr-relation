# lead-hr-relation

引き合いと担当者の可視化（MVP: **商談 × 標準5役割アサイン**の一覧）。

## Docker Compose でまとめて起動（推奨）

Docker が使える環境では、**Neo4j + バックエンド + フロント（Nginx）** を一度に起動できます。

1. ルートに `.env` を置く（任意。未設定時はパスワード `changeme` の開発デフォルト）。

2. ビルドと起動:

```bash
docker compose up --build -d
```

3. **シード**（初回。既存グラフは `DETACH DELETE` されます）:

```bash
docker compose exec -T neo4j cypher-shell -u neo4j -p "${NEO4J_PASSWORD:-changeme}" < backend/scripts/seed.cypher
```

4. ブラウザで **http://localhost:8080/deals** を開く（API は同一オリジンの `/api` → Nginx が `backend:8000` へ転送）。

公開ポート:

| サービス | ポート |
|----------|--------|
| フロント（Nginx） | **8080** |
| バックエンド（FastAPI /docs 含む） | **8000** |
| Neo4j Browser / Bolt | **7474** / **7687** |

停止: `docker compose down`（データボリュームを残す）。ボリュームごと消す場合は `docker compose down -v`。

---

## ローカル開発（Docker なし）

### 前提

- Python 3.12+（推奨は 3.14 系。未入手なら 3.12 で可）
- Node.js 20+（フロント用）

### 手順

1. リポジトリルートに `.env` を作成（`.env.example` をコピーして値を調整）。

2. Neo4j のみ Docker で起動する場合:

```bash
docker compose up -d neo4j
```

3. シード（上記 Docker Compose の `exec` 例と同様、cypher-shell で `backend/scripts/seed.cypher` を流す）。

4. バックエンド:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn lead_hr_relation.main:app --reload --host 0.0.0.0 --port 8000
```

5. フロント:

```bash
cd frontend
npm install
npm run dev
```

ブラウザ: http://localhost:5173/deals（`.env` の `VITE_API_BASE_URL=http://localhost:8000` を推奨）

## 開発用認証

`DEV_ALLOW_X_USER_ID=true` のとき、API は **`X-User-Id`** ヘッダでユーザー ID を受け取ります（本番では必ず差し替え）。フロント MVP は `user-001` 固定で呼び出します。

## テスト

```bash
cd backend && source .venv/bin/activate && pytest
```

Neo4j を実際に使う結合テストは `RUN_NEO4J_INTEGRATION=1` のときのみ実行されます。

## 仕様

`.kiro/specs/deal-role-assignments/`（要件・設計・タスク）。
