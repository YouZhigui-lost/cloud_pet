"""宠物领域模型：Pet、PetState、CareLog。"""

from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, CompatJSON, CreatedAtMixin, IdMixin, TimestampMixin, pk_id

if TYPE_CHECKING:
    from app.models.account import User

# 宠物种类
PET_SPECIES_CAT = "cat"
PET_SPECIES_DOG = "dog"


class Pet(Base, IdMixin, TimestampMixin):
    """云宠物：每个账号最多 2 只（PRD 5.6），由服务层校验。"""

    __tablename__ = "pets"

    owner_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(20), nullable=False)
    # cat / dog
    species: Mapped[str] = mapped_column(String(8), nullable=False)
    # male / female
    gender: Mapped[str] = mapped_column(String(8), nullable=False)
    birthday: Mapped[date | None] = mapped_column(Date, nullable=True)
    # 外观部件 key，例如 {"coat": "gold", "ears": "flop"}
    appearance: Mapped[dict[str, str]] = mapped_column(CompatJSON, default=dict, nullable=False)
    # 当前穿戴的超市配饰（来自背包）
    worn_items: Mapped[dict[str, str]] = mapped_column(CompatJSON, default=dict, nullable=False)
    # manual（手动捏宠）/ ai（V3 预留）
    appearance_kind: Mapped[str] = mapped_column(String(16), default="manual", nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    owner: Mapped[User] = relationship(back_populates="pets")
    state: Mapped[PetState | None] = relationship(back_populates="pet", uselist=False)

    __table_args__ = ({"comment": "云宠物"},)


class PetState(Base):
    """宠物状态：懒结算只存数值与 `settled_at`；`version` 为乐观锁。"""

    __tablename__ = "pet_states"

    pet_id: Mapped[int] = mapped_column(
        pk_id(), ForeignKey("pets.id", ondelete="CASCADE"), primary_key=True, autoincrement=False
    )
    # 五项属性，取值 0–100
    hunger: Mapped[int] = mapped_column(Integer, nullable=False)
    cleanliness: Mapped[int] = mapped_column(Integer, nullable=False)
    mood: Mapped[int] = mapped_column(Integer, nullable=False)
    health: Mapped[int] = mapped_column(Integer, nullable=False)
    intimacy: Mapped[int] = mapped_column(Integer, nullable=False)
    # 上次结算时间：再次访问时按与 settled_at 的时间差推算衰减
    settled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    # 接种保护截止时间：此前健康不下降（PRD 5.1.2、5.1.3）
    vaccine_protected_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    pet: Mapped[Pet] = relationship(back_populates="state")


class CareLog(Base, IdMixin, CreatedAtMixin):
    """照顾动作记录：任务计数与日记生成依赖此表；只追加。"""

    __tablename__ = "care_logs"

    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    # feed / walk / clean / play / checkup / vaccine
    action: Mapped[str] = mapped_column(String(16), nullable=False)
    # 是否为"有效动作"（PRD 5.1.2）
    effective: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    # 动作参数，例如 {"item_code": "basic_food", "duration": 20}
    params: Mapped[dict] = mapped_column(CompatJSON, default=dict, nullable=False)

    __table_args__ = (
        Index("ix_care_logs_pet_id_created_at", "pet_id", "created_at"),
        {"comment": "照顾动作记录"},
    )
