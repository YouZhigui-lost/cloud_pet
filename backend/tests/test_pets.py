"""宠物接口测试：创建、数量上限、当前宠物、字段校验。"""

from tests.conftest import GuestContext

PET_PAYLOAD = {
    "name": "豆豆",
    "species": "dog",
    "gender": "female",
    "birthday": "2026-01-01",
    "appearance": {"coat": "gold", "ears": "flop", "eyes": "round", "accessory": "bow"},
}


def test_no_current_pet_returns_40401(guest_client: GuestContext) -> None:
    """用户还没有宠物时，GET /pets/current 返回 404 / 40401。"""
    response = guest_client.client.get("/api/v1/pets/current", headers=guest_client.headers)
    assert response.status_code == 404
    assert response.json()["code"] == 40401


def test_create_pet_becomes_current(guest_client: GuestContext) -> None:
    """创建宠物成功（201）：初始状态正确、自动成为当前宠物。"""
    response = guest_client.client.post(
        "/api/v1/pets", json=PET_PAYLOAD, headers=guest_client.headers
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["code"] == 0
    data = body["data"]
    assert data["name"] == "豆豆"
    assert data["species"] == "dog"
    assert data["gender"] == "female"
    assert data["birthday"] == "2026-01-01"
    assert data["appearance"] == PET_PAYLOAD["appearance"]
    assert data["worn_items"] == {}
    assert data["appearance_kind"] == "manual"
    assert data["is_current"] is True
    assert data["state"]["hunger"] == 60
    assert data["state"]["cleanliness"] == 80
    assert data["state"]["mood"] == 80
    assert data["state"]["health"] == 100
    assert data["state"]["intimacy"] == 20
    assert data["state"]["vaccine_protected_until"] is None

    me = guest_client.client.get("/api/v1/users/me", headers=guest_client.headers).json()["data"]
    assert me["current_pet_id"] == data["id"]

    current = guest_client.client.get("/api/v1/pets/current", headers=guest_client.headers).json()[
        "data"
    ]
    assert current["id"] == data["id"]
    assert current["is_current"] is True


def test_second_self_created_pet_returns_40901(guest_client: GuestContext) -> None:
    """用户自行创建第二只宠物返回 409 / 40901。"""
    first = guest_client.client.post("/api/v1/pets", json=PET_PAYLOAD, headers=guest_client.headers)
    assert first.status_code == 201
    second = guest_client.client.post(
        "/api/v1/pets", json=PET_PAYLOAD, headers=guest_client.headers
    )
    assert second.status_code == 409
    assert second.json()["code"] == 40901

    listing = guest_client.client.get("/api/v1/pets", headers=guest_client.headers).json()["data"]
    assert len(listing) == 1
    assert listing[0]["is_current"] is True


def test_pet_list_shape(guest_client: GuestContext) -> None:
    """宠物列表项只包含约定字段。"""
    created = guest_client.client.post(
        "/api/v1/pets", json=PET_PAYLOAD, headers=guest_client.headers
    ).json()["data"]
    listing = guest_client.client.get("/api/v1/pets", headers=guest_client.headers).json()["data"]
    assert listing == [
        {
            "id": created["id"],
            "name": "豆豆",
            "species": "dog",
            "appearance": PET_PAYLOAD["appearance"],
            "is_current": True,
        }
    ]


def test_invalid_pet_payload_returns_40000(guest_client: GuestContext) -> None:
    """非法种类触发统一参数错误响应。"""
    response = guest_client.client.post(
        "/api/v1/pets",
        json={"name": "豆豆", "species": "dragon"},
        headers=guest_client.headers,
    )
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == 40000
    assert "species" in body["data"]
    assert body["request_id"]
