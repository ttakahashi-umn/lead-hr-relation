from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from lead_hr_relation.domain.model.person_ref import PersonRef
from lead_hr_relation.domain.model.role import StandardRole, all_roles


def _empty_assignments() -> dict[StandardRole, tuple[PersonRef, ...]]:
    return {r: () for r in all_roles()}


@dataclass(frozen=True, slots=True)
class Deal:
    id: str
    title: str
    assignments: Mapping[StandardRole, tuple[PersonRef, ...]]

    @staticmethod
    def create(
        deal_id: str,
        title: str,
        assignments: Mapping[StandardRole, tuple[PersonRef, ...]] | None = None,
    ) -> Deal:
        base = _empty_assignments()
        if assignments:
            unknown = set(assignments) - set(base)
            if unknown:
                raise ValueError(f"Unknown roles: {unknown}")
            for r, people in assignments.items():
                base[r] = tuple(people)
        return Deal(id=deal_id, title=title, assignments=dict(base))
