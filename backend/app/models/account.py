"""账号领域模型：User、AuthIdentity、AuthToken。"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, CreatedAtMixin, IdMixin, TimestampMixin, pk_id

if TYPE_CHECKING:
    from app.models.pet import Pet

# 用户状态
USER_STATUS_ACTIVE = "active"
USER_STATUS_DELETED = "deleted"


class User(Base, IdMixin, TimestampMixin):
    """用户：游客即 `is_guest=True` 的用户行；正式账号与游客同表，用 `is_guest` 区分。"""

    __tablename__ = "users"

    nickname: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_guest: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    # active / deleted（注销时由服务层改为 deleted 并写 deleted_at）
    status: Mapped[str] = mapped_column(String(16), default=USER_STATUS_ACTIVE, nullable=False)
    # 当前宠物；不建数据库外键（避免循环外键与 SQLite 重建表），由服务层保证属于本用户
    current_pet_id: Mapped[int | None] = mapped_column(pk_id(), nullable=True)
    # 初始 100 萌币为列默认值，不写流水（PRD 5.1.4 流水只允许四种原因）
    coin_balance: Mapped[int] = mapped_column(
        Integer, default=100, server_default="100", nullable=False
    )
    # 分享链接的来源参数（PRD R45），可空
    signup_channel: Mapped[str | None] = mapped_column(String(64), nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    tokens: Mapped[list[AuthToken]] = relationship(back_populates="user")
    identities: Mapped[list[AuthIdentity]] = relationship(back_populates="user")
    pets: Mapped[list[Pet]] = relationship(back_populates="owner")

    __table_args__ = ({"comment": "用户（含游客）"},)


class AuthIdentity(Base, IdMixin, CreatedAtMixin):
    """登录身份：一个用户可绑定多种登录方式（手机号、微信）。

    注销账号时删除该用户的身份行，即"手机号、微信标识清空"（PRD 5.6）。
    """

    __tablename__ = "auth_identities"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    # phone / wechat_mp / wechat_mini / wechat_app
    provider: Mapped[str] = mapped_column(String(32), nullable=False)
    # 手机号或 openid
    identifier: Mapped[str] = mapped_column(String(128), nullable=False)
    union_id: Mapped[str | None] = mapped_column(String(128), nullable=True)

    user: Mapped[User] = relationship(back_populates="identities")

    __table_args__ = (
        UniqueConstraint("provider", "identifier", name="uq_auth_identities_provider_identifier"),
        {"comment": "登录身份"},
    )


class AuthToken(Base, IdMixin, CreatedAtMixin):
    """不透明令牌：数据库只存 SHA-256 哈希；退出 / 注销时写 `revoked_at` 立即失效。"""

    __tablename__ = "auth_tokens"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    issued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # 客户端标识（h5 / wechat_mini 等），可空
    client: Mapped[str | None] = mapped_column(String(64), nullable=True)

    user: Mapped[User] = relationship(back_populates="tokens")

    __table_args__ = (
        Index("ix_auth_tokens_user_id", "user_id"),
        {"comment": "登录令牌（只存哈希）"},
    )
