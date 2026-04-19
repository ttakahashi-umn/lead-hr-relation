from __future__ import annotations

from typing import Protocol

from lead_hr_relation.domain.model.deal import Deal


class DealRepository(Protocol):
    def find_deals_for_user(self, user_id: str) -> list[Deal]:
        """Return deals scoped to the given user (see design / Cypher)."""
