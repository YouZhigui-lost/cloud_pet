"""账号接口：创建游客、退出登录。

后续接口（本阶段不实现，仅约定路径）：`POST /auth/phone/code`、`POST /auth/phone/login`、
`POST /auth/wechat/login`、`POST /auth/upgrade`（游客升级与合并）。
"""

from fastapi import APIRouter, Header, Request
from fastapi.responses import JSONResponse

from app.core.deps import DB, CurrentUser
from app.core.errors import AppError, ErrorCode
from app.core.response import ApiResponse, ok
from app.schemas.auth import AuthResult, GuestCreateRequest, LogoutResult
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/guest",
    response_model=ApiResponse[AuthResult],
    status_code=200,
    summary="创建游客账号并发放令牌",
)
def create_guest(request: Request, db: DB, body: GuestCreateRequest | None = None) -> JSONResponse:
    """创建游客（服务端的匿名账号）并返回不透明令牌；客户端保存在本地存储。"""
    payload = body or GuestCreateRequest()
    result = AuthService(db).create_guest(
        signup_channel=payload.signup_channel, client=payload.client
    )
    return ok(result, request=request)


@router.post(
    "/logout",
    response_model=ApiResponse[LogoutResult],
    summary="退出登录，撤销当前令牌",
)
def logout(
    request: Request,
    db: DB,
    user: CurrentUser,
    authorization: str | None = Header(default=None),
) -> JSONResponse:
    """撤销当前令牌；之后用该令牌访问受保护接口返回 40100。"""
    token = (authorization or "").partition(" ")[2].strip()
    if not token:
        raise AppError(ErrorCode.UNAUTHORIZED)
    AuthService(db).logout(token)
    return ok(LogoutResult(), request=request)
