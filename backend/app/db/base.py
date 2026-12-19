"""ORM 基类与跨库兼容类型。

SQLite / PostgreSQL 双库兼容要点（设计文档 4.3）：
- 自增主键：`BigInteger().with_variant(Integer, "sqlite")`，封装为 `pk_id()`；
- JSON 字段：`JSON().with_variant(postgresql.JSONB, "postgresql")`，封装为 `CompatJSON`；
- 金额：用整数"分"（`*_cents`），不用 Decimal；
- 所有 datetime 以 UTC 存储（`DateTime(timezone=True)`，Python 侧生成 UTC）。
"""

from datetime import datetime

from sqlalchemy import JSON, BigInteger, DateTime, Integer, event
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.core.time_utils import utc_now


class Base(DeclarativeBase):
    """全部模型的声明基类。"""


def pk_id() -> BigInteger:
    """跨库自增主键类型：PostgreSQL 用 BIGINT，SQLite 用 INTEGER PRIMARY KEY 自增。"""
    return BigInteger().with_variant(Integer(), "sqlite")


CompatJSON = JSON().with_variant(postgresql.JSONB(), "postgresql")
"""JSON 字段：PostgreSQL 得到 JSONB，SQLite 以 TEXT 存储。V1 不在 JSON 内做条件查询。"""


class IdMixin:
    """自增整数主键。"""

    id: Mapped[int] = mapped_column(pk_id(), primary_key=True, autoincrement=True)


class TimestampMixin:
    """创建 / 更新时间戳，由 Python 侧生成 UTC。"""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )


class CreatedAtMixin:
    """只追加的表（流水、日志）只需要创建时间。"""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


def enable_sqlite_foreign_keys(engine) -> None:
    """SQLite 默认不强制外键，在每次建立连接时打开 PRAGMA foreign_keys=ON。"""
    if engine.dialect.name != "sqlite":
        return

    @event.listens_for(engine, "connect")
    def _set_pragma(dbapi_connection, _connection_record) -> None:  # noqa: ANN001
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
