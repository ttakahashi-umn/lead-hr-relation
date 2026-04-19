from __future__ import annotations

import os

import pytest
from neo4j import GraphDatabase

from lead_hr_relation.domain.model.role import StandardRole
from lead_hr_relation.infrastructure.persistence.neo4j.config import AppSettings
from lead_hr_relation.infrastructure.persistence.neo4j.deal_repository_neo4j import Neo4jDealRepository


@pytest.mark.skipif(
    not os.getenv("RUN_NEO4J_INTEGRATION"),
    reason="Set RUN_NEO4J_INTEGRATION=1 and ensure Neo4j is seeded (scripts/seed.cypher)",
)
def test_neo4j_repository_returns_scoped_deals() -> None:
    settings = AppSettings()
    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_user, settings.neo4j_password),
    )
    try:
        repo = Neo4jDealRepository(driver)
        deals = repo.find_deals_for_user("user-001")
        ids = {d.id for d in deals}
        assert "deal-001" in ids
        assert "deal-002" in ids
        d1 = next(d for d in deals if d.id == "deal-001")
        assert len(d1.assignments[StandardRole.SALES]) >= 1
    finally:
        driver.close()
