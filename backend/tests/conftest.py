"""pytest 全局 fixtures。

每个测试函数：

1. 创建独立的临时 SQLite 文件；
2. 在该文件上执行 `alembic upgrade head`（验证真实迁移链路）；
3. 创建 FastAPI 测试客户端，覆盖 `get_db` 依赖，使接口访问同一个临时库。

注意：环境变量必须在导入 `app` 之前设置，否则 `app.db.session` 在模块导入时
就会按默认 DATABASE_URL 创建 `dev.db` 引擎。
"""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from alembic import command

BACKEND_DIR = Path(__file__).resolve().parents[1]

os.environ["ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from app.core.config import Settings, get_settings  # noqa: E402
from app.db.base import enable_sqlite_foreign_keys  # noqa: E402
from app.db.session import get_session  # noqa: E402
from app.main import create_app  # noqa: E402


@dataclass
class GuestContext:
    """已创建游客的测试上下文。"""

    client: TestClient
    token: str
    user: dict[str, Any]
    headers: dict[str, str]


@pytest.fixture
def db_url(tmp_path: Path) -> str:
    """当前测试使用的临时 SQLite 文件 URL（正斜杠路径，兼容 Windows）。"""
    return f"sqlite:///{(tmp_path / 'test.db').as_posix()}"


@pytest.fixture
def alembic_config(db_url: str) -> Config:
    """指向临时 SQLite 文件的 Alembic 配置。"""
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    config.set_main_option("prepend_sys_path", str(BACKEND_DIR))
    config.set_main_option("sqlalchemy.url", db_url)
    return config


@pytest.fixture
def migrated_db(db_url: str, alembic_config: Config) -> str:
    """在临时库上执行完整迁移。"""
    command.upgrade(alembic_config, "head")
    return db_url


@pytest.fixture
def db_session_factory(migrated_db: str) -> Iterator[sessionmaker[Session]]:
    """与临时库绑定的会话工厂，供测试直接构造数据（如第二只宠物）。"""
    engine = create_engine(migrated_db, connect_args={"check_same_thread": False})
    enable_sqlite_foreign_keys(engine)
    factory: sessionmaker[Session] = sessionmaker(
        bind=engine, autoflush=False, expire_on_commit=False
    )
    try:
        yield factory
    finally:
        engine.dispose()


@pytest.fixture
def test_settings() -> Settings:
    """测试环境配置：SQLite、内存库、无真实密钥。"""
    get_settings.cache_clear()
    return get_settings()


@pytest.fixture
def app_instance(test_settings: Settings, db_session_factory: sessionmaker[Session]) -> FastAPI:
    """FastAPI 应用实例：覆盖数据库会话依赖，指向临时库。"""
    app = create_app(test_settings)

    def override_get_session() -> Iterator[Session]:
        with db_session_factory() as db:
            yield db

    app.dependency_overrides[get_session] = override_get_session
    return app


@pytest.fixture
def client(app_instance: FastAPI) -> Iterator[TestClient]:
    """HTTP 测试客户端。"""
    with TestClient(app_instance) as test_client:
        yield test_client


@pytest.fixture
def guest_client(client: TestClient) -> GuestContext:
    """创建一个游客并返回令牌与请求头。"""
    response = client.post("/api/v1/auth/guest", json={})
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    return GuestContext(
        client=client,
        token=data["token"],
        user=data["user"],
        headers={"Authorization": f"Bearer {data['token']}"},
    )


def sqlite_path(db_url: str) -> str:
    """从 SQLAlchemy SQLite URL 中取出文件路径。"""
    return db_url.removeprefix("sqlite:///")


def table_names(db_url: str) -> set[str]:
    """列出库中的业务表（排除 SQLite 内部表）。"""
    with sqlite3.connect(sqlite_path(db_url)) as connection:
        rows = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name != 'alembic_version'"
        ).fetchall()
    return {row[0] for row in rows}
