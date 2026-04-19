from __future__ import annotations

from lead_hr_relation.domain.model.deal import Deal
from lead_hr_relation.domain.repositories.deal_repository import DealRepository


class ListScopedDealsUseCase:
    """Authenticated user id must come from auth layer, never raw client trust."""

    def __init__(self, repository: DealRepository) -> None:
        self._repository = repository

    def execute(self, user_id: str) -> list[Deal]:
        if not user_id or not user_id.strip():
            raise ValueError("user_id is required")
        return self._repository.find_deals_for_user(user_id.strip())
