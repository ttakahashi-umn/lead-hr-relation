from __future__ import annotations

from fastapi.testclient import TestClient


def test_list_deals_returns_json(client: TestClient) -> None:
    r = client.get("/api/deals", headers={"X-User-Id": "user-001"})
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["id"] == "deal-001"
    assert "assignments" in data[0]
    assert "SALES" in data[0]["assignments"]


def test_list_deals_unauthorized(client: TestClient) -> None:
    r = client.get("/api/deals")
    assert r.status_code == 401
