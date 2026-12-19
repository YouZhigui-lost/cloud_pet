"""账号最小链路测试：游客创建、令牌鉴权、退出登录。"""

from fastapi.testclient import TestClient

from tests.conftest import GuestContext


def test_create_guest_returns_token_and_user(client: TestClient) -> None:
    """创建游客返回不透明令牌、游客用户与初始 100 萌币。"""
    response = client.post("/api/v1/auth/guest", json={"client": "h5", "signup_channel": "src"})
    assert response.status_code == 200
    body = response.json()
    assert body["code"] == 0
    assert body["request_id"]
    data = body["data"]
    assert data["token"]
    assert data["expires_at"].endswith("Z")
    user = data["user"]
    assert user["is_guest"] is True
    assert user["status"] == "active"
    assert user["current_pet_id"] is None
    assert user["coin_balance"] == 100
    assert user["created_at"].endswith("Z")


def test_two_guests_are_different(client: TestClient) -> None:
    """重复创建游客得到不同用户与不同令牌。"""
    first = client.post("/api/v1/auth/guest", json={}).json()["data"]
    second = client.post("/api/v1/auth/guest", json={}).json()["data"]
    assert first["user"]["id"] != second["user"]["id"]
    assert first["token"] != second["token"]


def test_protected_route_without_token_returns_40100(client: TestClient) -> None:
    """不带令牌访问受保护接口：HTTP 401 + code 40100 + request_id。"""
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401
    body = response.json()
    assert body["code"] == 40100
    assert body["data"] is None
    assert body["request_id"]


def test_invalid_authorization_scheme_returns_40100(client: TestClient) -> None:
    """令牌格式错误（非 Bearer）返回 40100。"""
    response = client.get("/api/v1/users/me", headers={"Authorization": "Basic abc"})
    assert response.status_code == 401
    assert response.json()["code"] == 40100


def test_unknown_token_returns_40100(client: TestClient) -> None:
    """不存在的令牌返回 40100。"""
    response = client.get("/api/v1/users/me", headers={"Authorization": "Bearer not-a-token"})
    assert response.status_code == 401
    assert response.json()["code"] == 40100


def test_logout_revokes_token(guest_client: GuestContext) -> None:
    """退出后同一令牌立即失效。"""
    response = guest_client.client.post("/api/v1/auth/logout", headers=guest_client.headers)
    assert response.status_code == 200
    assert response.json()["data"]["revoked"] is True
    follow_up = guest_client.client.get("/api/v1/users/me", headers=guest_client.headers)
    assert follow_up.status_code == 401
    assert follow_up.json()["code"] == 40100
