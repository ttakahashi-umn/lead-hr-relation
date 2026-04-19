from __future__ import annotations

from enum import StrEnum


class StandardRole(StrEnum):
    SALES = "SALES"
    BUSINESS_DEVELOPMENT = "BUSINESS_DEVELOPMENT"
    SYSTEMS_DEVELOPMENT = "SYSTEMS_DEVELOPMENT"
    DESIGN = "DESIGN"
    AI_BIGDATA = "AI_BIGDATA"


ROLE_LABELS: dict[StandardRole, str] = {
    StandardRole.SALES: "営業",
    StandardRole.BUSINESS_DEVELOPMENT: "ビジネス開発",
    StandardRole.SYSTEMS_DEVELOPMENT: "システム開発",
    StandardRole.DESIGN: "デザイン",
    StandardRole.AI_BIGDATA: "AI / BigData 担当",
}


def all_roles() -> tuple[StandardRole, ...]:
    return tuple(StandardRole)

