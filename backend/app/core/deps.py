"""FastAPI 依赖：数据库会话、当前用户、分页参数。"""

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Header, Query
from sqlalchemy.orm import Session

from app.core.errors import AppError, ErrorCode
from app.core.logging import get_logger
from app.db.session import get_session
from app.models import User
from app.services.auth_service import AuthService

logger = get_logger("app.deps")

DB = Annotated[Session, Depends(get_session)]
"""数据库会话依赖。"""


def _extract_bearer_token(authorization: str | None) -> str:
    """从 `Authorization: Bearer <token>` 中取出令牌。"""
    if not authorization:
        raise AppError(ErrorCode.UNAUTHORIZED)
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise AppError(ErrorCode.UNAUTHORIZED)
    return token.strip()


def get_current_user(db: DB, authorization: str | None = Header(default=None)) -> User:
    """按令牌解析当前用户；令牌缺失、不存在、过期或已撤销均返回 40100。"""
    token = _extract_bearer_token(authorization)
    return AuthService(db).authenticate(token)


CurrentUser = Annotated[User, Depends(get_current_user)]
"""当前用户依赖（游客与正式账号均可）。"""


def require_formal_user(user: CurrentUser) -> User:
    """仅限正式账号的接口使用；游客访问返回 40301 GUEST_NOT_ALLOWED（框架阶段暂无接口使用）。"""
    if user.is_guest:
        raise AppError(ErrorCode.GUEST_NOT_ALLOWED)
    return user


FormalUser = Annotated[User, Depends(require_formal_user)]
"""正式账号用户依赖。"""


@dataclass(frozen=True)
class PaginationParams:
    """分页参数：page 从 1 开始，page_size 默认 20、最大 100。"""

    page: int
    page_size: int

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


def get_pagination(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginationParams:
    """解析分页查询参数。"""
    return PaginationParams(page=page, page_size=page_size)


Pagination = Annotated[PaginationParams, Depends(get_pagination)]
"""分页参数依赖（列表型接口使用；框架阶段的宠物列表最多 2 条，不分页）。"""
