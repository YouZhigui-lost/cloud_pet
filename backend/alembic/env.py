"""Alembic 迁移环境。

- 数据库地址来自 `app.core.config.Settings`（环境变量 / `backend/.env`），不在 alembic.ini 中写死；
- 目标元数据来自 `app.models.Base.metadata`，全部模型已在 `app/models/__init__.py` 导出；
- SQLite 启用 `render_as_batch = True`：改表结构时用"重建表"方式（设计文档 4.3）；
- 打开 `compare_type`，让 autogenerate 也能发现列类型变化。
"""

from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.db.base import enable_sqlite_foreign_keys
from app.models import Base  # noqa: F401  导入以注册全部模型

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

setup_logging()

target_metadata = Base.metadata


def get_database_url() -> str:
    """读取数据库地址。

    优先取 alembic.ini / 调用方设置的 sqlalchemy.url，否则用 Settings 的
    DATABASE_URL。测试（tests/conftest.py）会把临时 SQLite 文件的地址写进
    config，其余情况由环境变量 / .env 决定。
    """
    configured = config.get_main_option("sqlalchemy.url")
    if configured:
        return configured
    return get_settings().database_url


def run_migrations_offline() -> None:
    """在"离线"模式下运行迁移：只输出 SQL，不需要真实数据库连接。"""
    url = get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        render_as_batch=url.startswith("sqlite"),
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """在"在线"模式下运行迁移：创建引擎并按 URL 选择方言参数。"""
    url = get_database_url()
    section = config.get_section(config.config_ini_section) or {}
    section["sqlalchemy.url"] = url

    connectable = engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        connect_args={"check_same_thread": False} if url.startswith("sqlite") else {},
    )
    enable_sqlite_foreign_keys(connectable)

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            render_as_batch=url.startswith("sqlite"),
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
