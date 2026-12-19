"""数据库引擎与会话。

按 `DATABASE_URL` 选择连接参数：
- SQLite：`check_same_thread=False`（FastAPI 多线程访问）+ 打开外键约束；
- PostgreSQL：开启 `pool_pre_ping`，其余使用默认连接池参数。
"""

from collections.abc import Iterator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import get_settings
from app.db.base import enable_sqlite_foreign_keys

# 纯内存 SQLite 库：每次连接都是新库，必须用 StaticPool 共享同一个连接
MEMORY_SQLITE_URLS = ("sqlite://", "sqlite:///:memory:")


def create_db_engine(database_url: str) -> Engine:
    """根据数据库 URL 创建引擎，并应用方言相关的连接参数。"""
    if not database_url.startswith("sqlite"):
        return create_engine(database_url, pool_pre_ping=True)

    kwargs: dict = {"connect_args": {"check_same_thread": False}}
    if database_url in MEMORY_SQLITE_URLS:
        kwargs["poolclass"] = StaticPool
    engine = create_engine(database_url, **kwargs)
    enable_sqlite_foreign_keys(engine)
    return engine


engine: Engine = create_db_engine(get_settings().database_url)
"""进程级引擎（按 Settings 的 DATABASE_URL 创建）。"""

SessionLocal: sessionmaker[Session] = sessionmaker(
    bind=engine, autoflush=False, expire_on_commit=False
)


def get_session() -> Iterator[Session]:
    """每请求一个会话，请求结束即关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
