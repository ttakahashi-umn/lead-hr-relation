from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request
from neo4j import Driver

from lead_hr_relation.application.use_cases.list_scoped_deals import ListScopedDealsUseCase
from lead_hr_relation.infrastructure.persistence.neo4j.config import AppSettings
from lead_hr_relation.infrastructure.persistence.neo4j.deal_repository_neo4j import Neo4jDealRepository


@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()


def get_driver(request: Request) -> Driver:
    driver = getattr(request.app.state, "driver", None)
    if driver is None:
        raise RuntimeError("Neo4j driver is not initialized")
    return driver


def get_deal_repository(driver: Annotated[Driver, Depends(get_driver)]) -> Neo4jDealRepository:
    return Neo4jDealRepository(driver)


def get_list_scoped_deals_use_case(
    repo: Annotated[Neo4jDealRepository, Depends(get_deal_repository)],
) -> ListScopedDealsUseCase:
    return ListScopedDealsUseCase(repository=repo)


def get_current_user_id(
    settings: Annotated[AppSettings, Depends(get_settings)],
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
) -> str:
    if not settings.dev_allow_x_user_id:
        raise HTTPException(status_code=501, detail="認証方式が未設定です")
    if not x_user_id or not x_user_id.strip():
        raise HTTPException(status_code=401, detail="認証が必要です")
    return x_user_id.strip()
