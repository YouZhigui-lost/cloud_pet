"""健康检查接口测试。"""

from fastapi.testclient import TestClient


def test_health_ok(client: TestClient) -> None:
    """健康检查返回统一响应、数据库正常、request_id 一致。"""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["code"] == 0
    assert body["message"] == "ok"
    assert body["data"]["status"] == "ok"
    assert body["data"]["database"] == "ok"
    assert body["data"]["version"] == "0.1.0"
    assert body["data"]["env"] == "test"
    assert response.headers["X-Request-Id"]
    assert body["request_id"] == response.headers["X-Request-Id"]


def test_custom_request_id_is_echoed(client: TestClient) -> None:
    """调用方传入的 X-Request-Id 应原样回显。"""
    response = client.get("/api/v1/health", headers={"X-Request-Id": "qa-request-001"})
    assert response.status_code == 200
    assert response.json()["request_id"] == "qa-request-001"
    assert response.headers["X-Request-Id"] == "qa-request-001"
