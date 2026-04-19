from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from lead_hr_relation.domain.model.deal import Deal
from lead_hr_relation.domain.model.person_ref import PersonRef
from lead_hr_relation.domain.model.role import StandardRole


class PersonRead(BaseModel):
    id: str
    display_name: str

    @classmethod
    def from_domain(cls, p: PersonRef) -> PersonRead:
        return cls(id=p.id, display_name=p.display_name)


class DealRead(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    title: str
    assignments: dict[str, list[PersonRead]]

    @classmethod
    def from_domain(cls, deal: Deal) -> DealRead:
        assignments: dict[str, list[PersonRead]] = {}
        for role, people in deal.assignments.items():
            assignments[role.value] = [PersonRead.from_domain(p) for p in people]
        return cls(id=deal.id, title=deal.title, assignments=assignments)
