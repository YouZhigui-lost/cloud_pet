"""账号服务：创建游客、令牌发放与校验、退出登录。

令牌为不透明随机串：明文只在创建时返回给客户端，数据库只保存哈希（`app.core.security`）。
"""

from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import AppError, ErrorCode
from app.core.logging import get_logger
from app.core.security import generate_token, hash_token, verify_token
from app.core.time_utils import ensure_utc, utc_now
from app.models import AuthToken, User
from app.schemas.auth import AuthResult, UserOut

logger = get_logger("app.services.auth")


class AuthService:
    """游客与令牌相关业务。"""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_guest(
        self,
        signup_channel: str | None = None,
        client: str | None = None,
    ) -> AuthResult:
        """创建游客账号（`is_guest=True`，初始 100 萌币为列默认值）并发放令牌。"""
        user = User(is_guest=True, status="active", signup_channel=signup_channel)
        self.db.add(user)
        self.db.flush()  # 取得 user.id 后再写令牌
        token, expires_at = self._issue_token(user.id, client)
        self.db.commit()
        logger.info("guest created: user_id=%s", user.id)
        return AuthResult(token=token, expires_at=expires_at, user=UserOut.model_validate(user))

    def logout(self, token: str) -> None:
        """退出登录：撤销当前令牌（写 revoked_at），立即失效。"""
        auth_token = self._get_active_token(token)
        if auth_token is not None:
            auth_token.revoked_at = utc_now()
            self.db.commit()
            logger.info("token revoked: user_id=%s", auth_token.user_id)

    def authenticate(self, token: str) -> User:
        """按令牌解析当前用户；令牌不存在、已过期、已撤销或用户已注销均抛 40100。"""
        auth_token = self._get_active_token(token)
        if auth_token is None:
            raise AppError(ErrorCode.UNAUTHORIZED)
        user = self.db.get(User, auth_token.user_id)
        if user is None or user.status != "active":
            raise AppError(ErrorCode.UNAUTHORIZED)
        return user

    # ------------------------------------------------------------------ 内部方法

    def _issue_token(self, user_id: int, client: str | None) -> tuple[str, datetime]:
        """生成令牌并以哈希形式入库，返回明文与过期时间。"""
        token = generate_token()
        now = utc_now()
        expires_at = now + timedelta(days=get_settings().token_ttl_days)
        self.db.add(
            AuthToken(
                user_id=user_id,
                token_hash=hash_token(token),
                issued_at=now,
                expires_at=expires_at,
                client=client,
            )
        )
        return token, expires_at

    def _get_active_token(self, token: str) -> AuthToken | None:
        """按哈希查找令牌并校验：存在、未撤销、未过期，且哈希常量时间比较通过。"""
        token_hash = hash_token(token)
        auth_token = self.db.scalar(select(AuthToken).where(AuthToken.token_hash == token_hash))
        if auth_token is None:
            return None
        if not verify_token(token, auth_token.token_hash):
            return None
        if auth_token.revoked_at is not None:
            return None
        # SQLite 读回的时间是 naive 的，按 UTC 解释后再比较
        if ensure_utc(auth_token.expires_at) <= utc_now():
            return None
        return auth_token
