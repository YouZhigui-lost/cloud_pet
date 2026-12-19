"""经济领域模型：Item、Inventory、CoinLedger。"""

from __future__ import annotations

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, CompatJSON, CreatedAtMixin, IdMixin, TimestampMixin, pk_id

# 萌币流水的四种原因（PRD 5.1.4），流水只允许这四种
COIN_REASON_TASK_REWARD = "task_reward"
COIN_REASON_PURCHASE = "purchase"
COIN_REASON_TREATMENT = "treatment"
COIN_REASON_COMPENSATION = "compensation"
COIN_REASONS = (
    COIN_REASON_TASK_REWARD,
    COIN_REASON_PURCHASE,
    COIN_REASON_TREATMENT,
    COIN_REASON_COMPENSATION,
)


class Item(Base, IdMixin, TimestampMixin):
    """虚拟物品：食物 / 玩具 / 配饰；`is_virtual` 为 V2 实物预留。"""

    __tablename__ = "items"

    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    # food / toy / accessory
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    name: Mapped[str] = mapped_column(String(32), nullable=False)
    description: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    # 价格：整数萌币（不使用小数与 Decimal）
    price_coins: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    # 效果，例如 {"hunger": 20}
    effects: Mapped[dict] = mapped_column(CompatJSON, default=dict, nullable=False)
    icon_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_virtual: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    __table_args__ = ({"comment": "物品定义"},)


class Inventory(Base, IdMixin, TimestampMixin):
    """背包：食物消耗品，配饰与玩具永久拥有。"""

    __tablename__ = "inventories"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    qty: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    item: Mapped[Item] = relationship()

    __table_args__ = (
        UniqueConstraint("user_id", "item_id", name="uq_inventories_user_item"),
        {"comment": "背包"},
    )


class CoinLedger(Base, IdMixin, CreatedAtMixin):
    """萌币流水：只追加不修改，每笔变动都记录原因。"""

    __tablename__ = "coin_ledger"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    # 带符号整数：奖励为正，扣除为负
    delta: Mapped[int] = mapped_column(Integer, nullable=False)
    # task_reward / purchase / treatment / compensation
    reason: Mapped[str] = mapped_column(String(32), nullable=False)
    # 关联对象类型与 id，例如 ("order", 123)，可空
    ref_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    ref_id: Mapped[int | None] = mapped_column(pk_id(), nullable=True)
    balance_after: Mapped[int] = mapped_column(Integer, nullable=False)

    __table_args__ = (
        Index("ix_coin_ledger_user_id_created_at", "user_id", "created_at"),
        {"comment": "萌币流水（只追加）"},
    )
