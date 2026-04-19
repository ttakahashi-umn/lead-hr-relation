from __future__ import annotations

from collections import defaultdict

from neo4j import Driver

from lead_hr_relation.domain.model.deal import Deal
from lead_hr_relation.domain.model.person_ref import PersonRef
from lead_hr_relation.domain.model.role import StandardRole

_READ_ROWS = """
MATCH (me:Person {id: $user_id})-[:ASSIGNED_TO]->(d:Deal)
WITH DISTINCT d AS deal
OPTIONAL MATCH (p:Person)-[a:ASSIGNED_TO]->(deal)
RETURN deal.id AS deal_id,
       deal.title AS title,
       p.id AS person_id,
       p.display_name AS display_name,
       a.role AS role
ORDER BY deal_id, role, person_id
"""


class Neo4jDealRepository:
    def __init__(self, driver: Driver) -> None:
        self._driver = driver

    def find_deals_for_user(self, user_id: str) -> list[Deal]:
        with self._driver.session() as session:
            rows = session.run(_READ_ROWS, user_id=user_id).data()

        by_deal: dict[str, dict] = {}
        role_buckets: dict[str, dict[StandardRole, list[PersonRef]]] = defaultdict(
            lambda: defaultdict(list)
        )

        for row in rows:
            deal_id = row.get("deal_id")
            if deal_id is None:
                continue
            if deal_id not in by_deal:
                by_deal[deal_id] = {"title": row.get("title") or ""}
            person_id = row.get("person_id")
            role_raw = row.get("role")
            if person_id is None or role_raw is None:
                continue
            try:
                role = StandardRole(str(role_raw))
            except ValueError:
                continue
            display_name = row.get("display_name") or person_id
            role_buckets[deal_id][role].append(PersonRef(id=str(person_id), display_name=str(display_name)))

        deals: list[Deal] = []
        for deal_id, meta in by_deal.items():
            bucket = role_buckets[deal_id]
            assignments = {r: tuple(bucket[r]) for r in StandardRole}
            deals.append(Deal.create(deal_id=str(deal_id), title=str(meta["title"]), assignments=assignments))
        return deals
