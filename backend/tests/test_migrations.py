"""Alembic 迁移测试：空库升级、表结构断言、降级与再次升级。"""

import sqlite3

from alembic.config import Config

from alembic import command
from tests.conftest import sqlite_path, table_names

EXPECTED_TABLES = {
    "users",
    "auth_identities",
    "auth_tokens",
    "pets",
    "pet_states",
    "care_logs",
    "items",
    "inventories",
    "coin_ledger",
    "task_defs",
    "task_progress",
    "saving_goals",
    "saving_records",
    "badges",
    "user_badges",
    "diary_entries",
    "event_logs",
}


def test_upgrade_creates_all_tables(db_url: str, alembic_config: Config) -> None:
    """升级到 head 后，17 张业务表都存在。"""
    command.upgrade(alembic_config, "head")
    assert table_names(db_url) == EXPECTED_TABLES


def test_saving_goals_partial_unique_index(db_url: str, alembic_config: Config) -> None:
    """saving_goals 有"每个用户仅一个进行中目标"的部分唯一索引。"""
    command.upgrade(alembic_config, "head")
    with sqlite3.connect(sqlite_path(db_url)) as connection:
        rows = connection.execute(
            "SELECT sql FROM sqlite_master WHERE name = ?",
            ("uq_saving_goals_active_per_user",),
        ).fetchall()
    assert len(rows) == 1
    sql = rows[0][0].upper()
    assert "UNIQUE" in sql
    assert "STATUS = 'ACTIVE'" in sql


def test_downgrade_then_upgrade_again(db_url: str, alembic_config: Config) -> None:
    """降级到 base 不留业务表，再次升级仍成功。"""
    command.upgrade(alembic_config, "head")
    command.downgrade(alembic_config, "base")
    assert table_names(db_url) == set()
    command.upgrade(alembic_config, "head")
    assert table_names(db_url) == EXPECTED_TABLES
