from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from lead_hr_relation.application.use_cases.list_scoped_deals import ListScopedDealsUseCase
from lead_hr_relation.presentation.api.deps import get_current_user_id, get_list_scoped_deals_use_case
from lead_hr_relation.presentation.schemas.deals import DealRead

router = APIRouter()


@router.get("/deals", response_model=list[DealRead])
def list_deals(
    user_id: Annotated[str, Depends(get_current_user_id)],
    use_case: Annotated[ListScopedDealsUseCase, Depends(get_list_scoped_deals_use_case)],
) -> list[DealRead]:
    deals = use_case.execute(user_id)
    return [DealRead.from_domain(d) for d in deals]
