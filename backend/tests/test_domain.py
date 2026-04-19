from __future__ import annotations

import pytest

from lead_hr_relation.domain.model.deal import Deal
from lead_hr_relation.domain.model.person_ref import PersonRef
from lead_hr_relation.domain.model.role import ROLE_LABELS, StandardRole


def test_all_roles_have_labels() -> None:
    for r in StandardRole:
        assert r in ROLE_LABELS
        assert len(ROLE_LABELS[r]) > 0


def test_deal_always_has_five_roles() -> None:
    d = Deal.create("d1", "タイトル")
    assert set(d.assignments.keys()) == set(StandardRole)
    for r in StandardRole:
        assert d.assignments[r] == ()


def test_multiple_assignees_same_role() -> None:
    d = Deal.create(
        "d1",
        "t",
        {
            StandardRole.SALES: (
                PersonRef("a", "A"),
                PersonRef("b", "B"),
            ),
        },
    )
    assert len(d.assignments[StandardRole.SALES]) == 2
