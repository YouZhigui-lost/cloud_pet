"""统一响应模型。

成功：{"code": 0, "message": "ok", "data": ..., "request_id": "..."}
失败：{"code": 40100, "message": "未登录或登录已失效", "data": null, "request_id": "..."}
失败响应的构造见 `app.core.errors.build_error_response`。
"""

from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.core.logging import get_request_id


class ApiResponse[T](BaseModel):
    """所有接口的统一响应结构。"""

    code: int = 0
    message: str = "ok"
    data: T | None = None
    request_id: str = "-"


class PageData[T](BaseModel):
    """分页数据：{"items": [...], "total": N, "page": P, "page_size": S}。"""

    items: list[T]
    total: int
    page: int
    page_size: int

    @property
    def pages(self) -> int:
        """总页数。"""
        return (self.total + self.page_size - 1) // self.page_size if self.page_size else 0


def request_id_of(request: Request | None) -> str:
    """优先取请求上下文中的 request_id，否则取当前日志上下文。"""
    if request is not None and getattr(request.state, "request_id", None):
        return str(request.state.request_id)
    return get_request_id()


def ok(data: Any = None, *, request: Request | None = None, status_code: int = 200) -> JSONResponse:
    """构造成功响应。`data` 请传入 Pydantic 模型或可 JSON 序列化的对象（时间为 ISO UTC）。"""
    body = ApiResponse(code=0, message="ok", data=data, request_id=request_id_of(request))
    return JSONResponse(status_code=status_code, content=body.model_dump(mode="json"))
