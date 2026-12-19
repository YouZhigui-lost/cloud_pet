"""账号相关的请求 / 响应模型。"""

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import UTCDatetime


class GuestCreateRequest(BaseModel):
    """创建游客：请求体可空；`signup_channel` 为分享链接的来源参数（PRD R45），可空。"""

    signup_channel: str | None = Field(default=None, max_length=64)
    client: str | None = Field(default=None, max_length=64)


class UserOut(BaseModel):
    """用户信息（与前端 `types/models.ts` 的 `User` 字段同名）。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nickname: str | None = None
    is_guest: bool
    status: str
    current_pet_id: int | None = None
    coin_balance: int
    created_at: UTCDatetime


class AuthResult(BaseModel):
    """创建游客 / 登录接口返回的数据：令牌 + 用户。"""

    token: str
    expires_at: UTCDatetime
    user: UserOut


class LogoutResult(BaseModel):
    """退出登录的结果。"""

    revoked: bool = True
