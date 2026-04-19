# lead-hr-relation

引き合いと担当者の可視化（MVP: **商談 × 標準5役割アサイン**の一覧）。

## 前提

- Docker（Neo4j 用）
- Python 3.12+（推奨は 3.14 系。未入手なら 3.12 で可）
- Node.js 20+（フロント用）

## セットアップ

1. リポジトリルートに `.env` を作成（`.env.example` をコピーして値を調整）。

2. Neo4j を起動:

```bash
docker compose up -d
```

3. シード（初回のみ、既存データは `DETACH DELETE` されます）:

```bash
# Neo4j Browser または cypher-shell で backend/scripts/seed.cypher を実行
# 例: docker compose exec neo4j cypher-shell -u neo4j -p changeme -f /path/to/seed.cypher
```

ローカルでファイルをマウントしていない場合は、Neo4j Browser で `backend/scripts/seed.cypher` の内容を貼り付け実行してください。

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

ブラウザ: http://localhost:5173/deals

## 開発用認証

`DEV_ALLOW_X_USER_ID=true` のとき、API は **`X-User-Id`** ヘッダでユーザー ID を受け取ります（本番では必ず差し替え）。フロント MVP は `user-001` 固定で呼び出します。

## テスト

```bash
cd backend && source .venv/bin/activate && pytest
```

Neo4j を実際に使う結合テストは `RUN_NEO4J_INTEGRATION=1` のときのみ実行されます。

## 仕様

`.kiro/specs/deal-role-assignments/`（要件・設計・タスク）。
