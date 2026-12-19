"""错误码与全局异常处理。

错误码格式：HTTP 状态码 × 100 + 序号，共 5 位（设计文档 5.2）。
业务错误统一抛出 `AppError`，由全局处理器转换为统一响应，路由里不手写错误响应。
"""

from enum import IntEnum
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import get_logger
from app.core.response import ApiResponse, request_id_of

logger = get_logger("app.errors")


class ErrorCode(IntEnum):
    """全部错误码。前两位与 HTTP 类别一致，便于排查。"""

    OK = 0
    BAD_REQUEST = 40000
    UNAUTHORIZED = 40100
    FORBIDDEN = 40300
    GUEST_NOT_ALLOWED = 40301
    NOT_FOUND = 40400
    NO_CURRENT_PET = 40401
    CONFLICT = 40900
    PET_LIMIT_REACHED = 40901
    RATE_LIMITED = 42900
    INTERNAL_ERROR = 50000


# 错误码 → 默认提示文案
DEFAULT_MESSAGES: dict[ErrorCode, str] = {
    ErrorCode.OK: "ok",
    ErrorCode.BAD_REQUEST: "请求参数错误",
    ErrorCode.UNAUTHORIZED: "未登录或登录已失效",
    ErrorCode.FORBIDDEN: "无权操作",
    ErrorCode.GUEST_NOT_ALLOWED: "游客不允许该操作，请先登录",
    ErrorCode.NOT_FOUND: "资源不存在",
    ErrorCode.NO_CURRENT_PET: "当前没有宠物",
    ErrorCode.CONFLICT: "资源冲突",
    ErrorCode.PET_LIMIT_REACHED: "已经有一只宠物了，不能再领养",
    ErrorCode.RATE_LIMITED: "请求过于频繁",
    ErrorCode.INTERNAL_ERROR: "服务器内部错误",
}


def http_status_for(code: int) -> int:
    """由错误码推导 HTTP 状态码（错误码前两位即 HTTP 类别）。"""
    if code == ErrorCode.OK:
        return 200
    return code // 100


class AppError(Exception):
    """业务错误：携带错误码、可选的自定义文案与附加数据。"""

    def __init__(
        self,
        code: ErrorCode,
        message: str | None = None,
        data: Any = None,
        *,
        http_status: int | None = None,
    ) -> None:
        self.code = code
        self.message = message or DEFAULT_MESSAGES.get(code, "请求失败")
        self.data = data
        self.http_status = http_status or http_status_for(code)
        super().__init__(self.message)


def build_error_response(
    request: Request | None,
    code: int,
    message: str | None = None,
    data: Any = None,
    status_code: int | None = None,
) -> JSONResponse:
    """构造统一格式的失败响应。"""
    status = status_code or http_status_for(code)
    body = ApiResponse(
        code=code,
        message=message or DEFAULT_MESSAGES.get(code, "请求失败"),  # type: ignore[arg-type]
        data=data,
        request_id=request_id_of(request),
    )
    return JSONResponse(status_code=status, content=body.model_dump(mode="json"))


def register_exception_handlers(app: FastAPI) -> None:
    """注册全局异常处理器，保证所有响应都是统一格式并带 request_id。"""

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return build_error_response(request, exc.code, exc.message, exc.data, exc.http_status)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        # data 为 {"field": "说明"}，字段路径用点号连接（去掉 body / query / path 等位置前缀）
        field_errors: dict[str, str] = {}
        for error in exc.errors():
            loc = [
                str(item) for item in error.get("loc", ()) if item not in ("body", "query", "path")
            ]
            field = ".".join(loc) or "body"
            field_errors[field] = error.get("msg", "参数不合法")
        return build_error_response(request, ErrorCode.BAD_REQUEST, data=field_errors)

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_error(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        """框架级 HTTP 异常（路由不存在、方法不允许等）也返回统一结构。

        业务错误码与 HTTP 状态码解耦：404 → 40400，405 → 40000；
        HTTP 状态码保留 Starlette 的原值，request_id 沿用请求上下文。
        """
        if exc.status_code == 404:
            code = ErrorCode.NOT_FOUND
            message: str | None = DEFAULT_MESSAGES[ErrorCode.NOT_FOUND]
        elif exc.status_code == 405:
            code = ErrorCode.BAD_REQUEST
            message = "请求方法不允许"
        elif 400 <= exc.status_code < 500:
            code = ErrorCode.BAD_REQUEST
            message = str(exc.detail) if exc.detail else None
        else:
            code = ErrorCode.INTERNAL_ERROR
            message = None
        return build_error_response(request, code, message, status_code=exc.status_code)

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        # 不向前端暴露细节；日志中含 request_id
        logger.exception("unhandled error: %s", exc)
        return build_error_response(request, ErrorCode.INTERNAL_ERROR)
