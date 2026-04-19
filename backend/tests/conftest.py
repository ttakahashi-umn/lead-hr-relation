from __future__ import annotations

import os
from collections.abc import Generator

import pytest
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient
from neo4j import GraphDatabase

from lead_hr_relation.domain.model.deal import Deal
from lead_hr_relation.domain.model.person_ref import PersonRef
from lead_hr_relation.domain.model.role import StandardRole
from lead_hr_relation.domain.repositories.deal_repository import DealRepository
from lead_hr_relation.infrastructure.persistence.neo4j.config import AppSettings
from lead_hr_relation.presentation.api import deps as deps_module
from lead_hr_relation.presentation.api.routers import deals as deals_router


class FakeDealRepository:
    def __init__(self, deals: list[Deal]) -> None:
        self._deals = deals

    def find_deals_for_user(self, user_id: str) -> list[Deal]:
        return list(self._deals)


@pytest.fixture
def sample_deals() -> list[Deal]:
    return [
        Deal.create(
            "deal-001",
            "サンプル商談",
            {
                StandardRole.SALES: (PersonRef("u1", "山田"),),
            },
        )
    ]


@pytest.fixture
def client(sample_deals: list[Deal]) -> Generator[TestClient, None, None]:
    os.environ.setdefault("NEO4J_URI", "bolt://localhost:7687")
    os.environ.setdefault("NEO4J_USER", "neo4j")
    os.environ.setdefault("NEO4J_PASSWORD", "changeme")
    os.environ.setdefault("DEV_ALLOW_X_USER_ID", "true")
    os.environ.setdefault("FRONTEND_ORIGIN", "http://testserver")

    deps_module.get_settings.cache_clear()

    app = FastAPI()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(deals_router.router, prefix="/api")

    def fake_repo() -> DealRepository:
        return FakeDealRepository(sample_deals)

    def fake_user(x_user_id: str | None = Header(default=None, alias="X-User-Id")) -> str:
        if not x_user_id or not x_user_id.strip():
            raise HTTPException(status_code=401, detail="認証が必要です")
        return x_user_id.strip()

    app.dependency_overrides[deps_module.get_deal_repository] = fake_repo
    app.dependency_overrides[deps_module.get_current_user_id] = fake_user

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
    deps_module.get_settings.cache_clear()


@pytest.fixture(scope="session")
def neo4j_configured() -> bool:
    uri = os.getenv("NEO4J_URI", "")
    if not uri:
        return False
    try:
        s = AppSettings()
        driver = GraphDatabase.driver(s.neo4j_uri, auth=(s.neo4j_user, s.neo4j_password))
        driver.verify_connectivity()
        driver.close()
        return True
    except Exception:
        return False
