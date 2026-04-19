# ルートの .env があれば読み込み（NEO4J_PASSWORD など）
-include .env
export

NEO4J_PASSWORD ?= changeme
COMPOSE ?= docker compose
SEED ?= backend/scripts/seed.cypher

.PHONY: help up up-fast down down-v seed ps logs

help:
	@echo "Docker Compose（Neo4j + backend + frontend）"
	@echo ""
	@echo "  make up        ビルドしてバックグラウンド起動（docker compose up -d --build）"
	@echo "  make up-fast   ビルドなしで起動（docker compose up -d）"
	@echo "  make down      停止（ボリュームは残す）"
	@echo "  make down-v    停止し Neo4j データボリュームも削除"
	@echo "  make seed      シード投入（$(SEED)。既存グラフは script 内で削除される場合あり）"
	@echo "  make ps        コンテナ状態"
	@echo "  make logs      全サービスのログをフォロー（Ctrl+C で終了）"
	@echo ""
	@echo "NEO4J_PASSWORD は .env または環境変数で指定（未指定時は changeme）。"

up:
	$(COMPOSE) up -d --build

up-fast:
	$(COMPOSE) up -d

down:
	$(COMPOSE) down

down-v:
	$(COMPOSE) down -v

seed:
	$(COMPOSE) exec -T neo4j cypher-shell -u neo4j -p "$(NEO4J_PASSWORD)" < $(SEED)

ps:
	$(COMPOSE) ps

logs:
	$(COMPOSE) logs -f
