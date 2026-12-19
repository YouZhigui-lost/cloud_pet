"""用户接口测试：当前用户、当前宠物切换与归属校验。"""

from datetime import timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.core.time_utils import utc_now
from app.models import Pet, PetState
from tests.conftest import GuestContext


def test_get_me(guest_client: GuestContext) -> None:
    """当前用户接口返回游客信息。"""
    response = guest_client.client.get("/api/v1/users/me", headers=guest_client.headers)
    assert response.status_code == 200
    body = response.json()
    assert body["code"] == 0
    assert body["data"]["id"] == guest_client.user["id"]
    assert body["data"]["is_guest"] is True
    assert body["data"]["coin_balance"] == 100


def test_switch_to_foreign_pet_returns_40300(
    guest_client: GuestContext, client: TestClient
) -> None:
    """把别人的宠物设为当前宠物返回 403 / 40300。"""
    other = client.post("/api/v1/auth/guest", json={}).json()["data"]
    other_headers = {"Authorization": f"Bearer {other['token']}"}
    created = client.post(
        "/api/v1/pets",
        json={"name": "别家的宠物", "species": "cat", "appearance": {"coat": "white"}},
        headers=other_headers,
    )
    assert created.status_code == 201
    foreign_pet_id = created.json()["data"]["id"]

    response = guest_client.client.put(
        "/api/v1/users/me/current-pet",
        json={"pet_id": foreign_pet_id},
        headers=guest_client.headers,
    )
    assert response.status_code == 403
    assert response.json()["code"] == 40300


def test_switch_between_two_owned_pets(
    guest_client: GuestContext, db_session_factory: sessionmaker[Session]
) -> None:
    """手动构造第二只宠物（模拟账号合并）后可切换，当前宠物随之变化。"""
    first = guest_client.client.post(
        "/api/v1/pets",
        json={"name": "豆豆", "species": "dog", "appearance": {"coat": "gold"}},
        headers=guest_client.headers,
    )
    assert first.status_code == 201
    first_pet_id = first.json()["data"]["id"]

    now = utc_now()
    with db_session_factory() as db:
        second = Pet(
            owner_user_id=guest_client.user["id"],
            name="圆圆",
            species="cat",
            gender="female",
            birthday=None,
            appearance={"coat": "white"},
            worn_items={},
            appearance_kind="manual",
        )
        db.add(second)
        db.flush()
        db.add(
            PetState(
                pet_id=second.id,
                hunger=60,
                cleanliness=80,
                mood=80,
                health=100,
                intimacy=20,
                settled_at=now - timedelta(minutes=1),
            )
        )
        db.commit()
        second_pet_id = second.id

    response = guest_client.client.put(
        "/api/v1/users/me/current-pet",
        json={"pet_id": second_pet_id},
        headers=guest_client.headers,
    )
    assert response.status_code == 200
    assert response.json()["data"]["current_pet_id"] == second_pet_id

    current = guest_client.client.get("/api/v1/pets/current", headers=guest_client.headers)
    assert current.status_code == 200
    assert current.json()["data"]["id"] == second_pet_id
    assert current.json()["data"]["id"] != first_pet_id

    listing = guest_client.client.get("/api/v1/pets", headers=guest_client.headers).json()["data"]
    assert len(listing) == 2
    assert [item["id"] for item in listing if item["is_current"]] == [second_pet_id]
