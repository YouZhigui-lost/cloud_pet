"""初始表结构：V1 全部核心表（17 张），只建表，不写入任何业务数据。

Revision ID: 0001
Revises:
Create Date: 2026-12-19

SQLite / PostgreSQL 双库兼容（设计文档 4.3）：
- 自增主键用 BigInteger 的 SQLite 变体（INTEGER PRIMARY KEY 才会自增）；
- JSON 字段在 PostgreSQL 上为 JSONB，SQLite 上为 TEXT；
- 部分唯一索引同时写出两种方言的 where 子句。
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def _pk() -> sa.BigInteger:
    """跨库自增主键类型。"""
    return sa.BigInteger().with_variant(sa.Integer(), "sqlite")


def _json() -> sa.JSON:
    """跨库 JSON 类型：PostgreSQL 为 JSONB。"""
    return sa.JSON().with_variant(postgresql.JSONB(), "postgresql")


def upgrade() -> None:
    # 所有时间戳由 Python 侧生成 UTC（app.core.time_utils.utc_now），迁移中不设服务器默认值
    op.create_table(
        "users",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("nickname", sa.String(length=32), nullable=True),
        sa.Column("is_guest", sa.Boolean(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("current_pet_id", _pk(), nullable=True),
        sa.Column("coin_balance", sa.Integer(), server_default=sa.text("100"), nullable=False),
        sa.Column("signup_channel", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        comment="用户（含游客）",
    )

    op.create_table(
        "auth_identities",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("user_id", _pk(), nullable=False),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("identifier", sa.String(length=128), nullable=False),
        sa.Column("union_id", sa.String(length=128), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("provider", "identifier", name="uq_auth_identities_provider_identifier"),
        comment="登录身份",
    )

    op.create_table(
        "auth_tokens",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("user_id", _pk(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("issued_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("client", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash", name="uq_auth_tokens_token_hash"),
        comment="登录令牌（只存哈希）",
    )
    op.create_index("ix_auth_tokens_user_id", "auth_tokens", ["user_id"])

    op.create_table(
        "pets",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("owner_user_id", _pk(), nullable=False),
        sa.Column("name", sa.String(length=20), nullable=False),
        sa.Column("species", sa.String(length=8), nullable=False),
        sa.Column("gender", sa.String(length=8), nullable=False),
        sa.Column("birthday", sa.Date(), nullable=True),
        sa.Column("appearance", _json(), nullable=False),
        sa.Column("worn_items", _json(), nullable=False),
        sa.Column("appearance_kind", sa.String(length=16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        comment="云宠物",
    )
    op.create_index("ix_pets_owner_user_id", "pets", ["owner_user_id"])

    op.create_table(
        "pet_states",
        sa.Column("pet_id", _pk(), autoincrement=False, nullable=False),
        sa.Column("hunger", sa.Integer(), nullable=False),
        sa.Column("cleanliness", sa.Integer(), nullable=False),
        sa.Column("mood", sa.Integer(), nullable=False),
        sa.Column("health", sa.Integer(), nullable=False),
        sa.Column("intimacy", sa.Integer(), nullable=False),
        sa.Column("settled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("vaccine_protected_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["pet_id"], ["pets.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("pet_id"),
        comment="宠物状态",
    )

    op.create_table(
        "care_logs",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("pet_id", _pk(), nullable=False),
        sa.Column("user_id", _pk(), nullable=False),
        sa.Column("action", sa.String(length=16), nullable=False),
        sa.Column("effective", sa.Boolean(), nullable=False),
        sa.Column("params", _json(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["pet_id"], ["pets.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        comment="照顾动作记录",
    )
    op.create_index("ix_care_logs_pet_id_created_at", "care_logs", ["pet_id", "created_at"])

    op.create_table(
        "items",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("kind", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=32), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=False),
        sa.Column("price_coins", sa.Integer(), nullable=False),
        sa.Column("effects", _json(), nullable=False),
        sa.Column("icon_url", sa.String(length=255), nullable=True),
        sa.Column("is_virtual", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_items_code"),
        comment="物品定义",
    )

    op.create_table(
        "inventories",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("user_id", _pk(), nullable=False),
        sa.Column("item_id", _pk(), nullable=False),
        sa.Column("qty", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["item_id"], ["items.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "item_id", name="uq_inventories_user_item"),
        comment="背包",
    )

    op.create_table(
        "coin_ledger",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("user_id", _pk(), nullable=False),
        sa.Column("delta", sa.Integer(), nullable=False),
        sa.Column("reason", sa.String(length=32), nullable=False),
        sa.Column("ref_type", sa.String(length=32), nullable=True),
        sa.Column("ref_id", _pk(), nullable=True),
        sa.Column("balance_after", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        comment="萌币流水（只追加）",
    )
    op.create_index("ix_coin_ledger_user_id_created_at", "coin_ledger", ["user_id", "created_at"])

    op.create_table(
        "task_defs",
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("kind", sa.String(length=16), nullable=False),
        sa.Column("title", sa.String(length=64), nullable=False),
        sa.Column("target_action", sa.String(length=16), nullable=False),
        sa.Column("target_count", sa.Integer(), nullable=False),
        sa.Column("reward_coins", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("code"),
        comment="任务定义",
    )

    op.create_table(
        "task_progress",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("user_id", _pk(), nullable=False),
        sa.Column("pet_id", _pk(), nullable=True),
        sa.Column("task_code", sa.String(length=32), nullable=False),
        sa.Column("period_date", sa.Date(), nullable=False),
        sa.Column("progress", sa.Integer(), nullable=False),
        sa.Column("claimed", sa.Boolean(), nullable=False),
        sa.Column("claimed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["pet_id"], ["pets.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["task_code"], ["task_defs.code"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "task_code", "user_id", "period_date", name="uq_task_progress_task_user_period"
        ),
        comment="任务进度",
    )

    op.create_table(
        "saving_goals",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("user_id", _pk(), nullable=False),
        sa.Column("pet_id", _pk(), nullable=False),
        sa.Column("title", sa.String(length=32), nullable=False),
        sa.Column("target_amount_cents", sa.Integer(), nullable=False),
        sa.Column("deadline", sa.Date(), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("free_vaccination_granted", sa.Boolean(), nullable=False),
        sa.Column("linked_account_id", sa.String(length=64), nullable=True),
        sa.Column("achieved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["pet_id"], ["pets.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        comment="储蓄目标",
    )
    # 同时只能有一个进行中的目标（PRD 5.4）：部分唯一索引，两种方言都支持
    op.create_index(
        "uq_saving_goals_active_per_user",
        "saving_goals",
        ["user_id"],
        unique=True,
        postgresql_where=sa.text("status = 'active'"),
        sqlite_where=sa.text("status = 'active'"),
    )
    op.create_index("ix_saving_goals_user_id_status", "saving_goals", ["user_id", "status"])

    op.create_table(
        "saving_records",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("goal_id", _pk(), nullable=False),
        sa.Column("amount_cents", sa.Integer(), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["goal_id"], ["saving_goals.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        comment="储蓄记录（只追加）",
    )
    op.create_index(
        "ix_saving_records_goal_id_created_at", "saving_records", ["goal_id", "created_at"]
    )

    op.create_table(
        "badges",
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=32), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=False),
        sa.Column("icon_url", sa.String(length=255), nullable=True),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("code"),
        comment="徽章定义",
    )

    op.create_table(
        "user_badges",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("user_id", _pk(), nullable=False),
        sa.Column("pet_id", _pk(), nullable=True),
        sa.Column("badge_code", sa.String(length=32), nullable=False),
        sa.Column("earned_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["pet_id"], ["pets.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["badge_code"], ["badges.code"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "badge_code", "pet_id", name="uq_user_badges_user_badge_pet"),
        comment="用户徽章",
    )

    op.create_table(
        "diary_entries",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("pet_id", _pk(), nullable=False),
        sa.Column("user_id", _pk(), nullable=False),
        sa.Column("entry_date", sa.Date(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("template_id", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["pet_id"], ["pets.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("pet_id", "entry_date", name="uq_diary_entries_pet_date"),
        comment="宠物日记",
    )

    op.create_table(
        "event_logs",
        sa.Column("id", _pk(), autoincrement=True, nullable=False),
        sa.Column("anonymous_id", sa.String(length=64), nullable=True),
        sa.Column("user_id", _pk(), nullable=True),
        sa.Column("event", sa.String(length=64), nullable=False),
        sa.Column("props", _json(), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        comment="埋点事件（只追加）",
    )
    op.create_index("ix_event_logs_event_ts", "event_logs", ["event", "ts"])
    op.create_index("ix_event_logs_user_id_ts", "event_logs", ["user_id", "ts"])


# 按依赖倒序删除
_DOWNGRADE_ORDER: Sequence[str] = (
    "event_logs",
    "diary_entries",
    "user_badges",
    "badges",
    "saving_records",
    "saving_goals",
    "task_progress",
    "task_defs",
    "coin_ledger",
    "inventories",
    "items",
    "care_logs",
    "pet_states",
    "pets",
    "auth_tokens",
    "auth_identities",
    "users",
)


def downgrade() -> None:
    for table_name in _DOWNGRADE_ORDER:
        op.drop_table(table_name)
