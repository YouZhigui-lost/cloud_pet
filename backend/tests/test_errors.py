"""框架级 HTTP 异常的响应格式测试（404 / 405）。"""

from fastapi.testclient import TestClient


def test_unknown_path_uses_unified_response(client: TestClient) -> None:
    """路由不存在：HTTP 404 + 业务码 40400 + 统一字段 + request_id。"""
    response = client.get("/api/v1/no-such-path")
    assert response.status_code == 404
    body = response.json()
    assert set(body) == {"code", "message", "data", "request_id"}
    assert body["code"] == 40400
    assert body["message"] == "资源不存在"
    assert body["data"] is None
    assert body["request_id"]
    assert body["request_id"] == response.headers["X-Request-Id"]


def test_wrong_method_uses_unified_response(client: TestClient) -> None:
    """方法与路由不匹配：HTTP 405 + 业务码 40000 + 统一字段 + request_id。"""
    response = client.get("/api/v1/auth/guest")
    assert response.status_code == 405
    body = response.json()
    assert set(body) == {"code", "message", "data", "request_id"}
    assert body["code"] == 40000
    assert body["message"] == "请求方法不允许"
    assert body["data"] is None
    assert body["request_id"] == response.headers["X-Request-Id"]
