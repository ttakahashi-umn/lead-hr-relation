# lead-hr-relation backend

Python 3.12+（プロダクト方針は 3.14 想定。未提供環境は 3.12 以上で動作確認）。

## セットアップ

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## 起動

ルートの `.env` を `.env.example` からコピーし、Neo4j を起動したうえで:

```bash
uvicorn lead_hr_relation.main:app --reload --host 0.0.0.0 --port 8000
```

OpenAPI: http://localhost:8000/docs

## 開発用認証

`DEV_ALLOW_X_USER_ID=true` のとき、`X-User-Id` ヘッダでユーザー ID を渡す（本番では必ず差し替え）。

## テスト

```bash
pytest
```

Neo4j 結合テストは `NEO4J_URI` が設定され接続可能なときのみ実行されます。
