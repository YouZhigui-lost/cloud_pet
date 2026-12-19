"""SQLAlchemy 模型汇总导出。

Alembic `env.py` 通过导入本模块的 `Base`，让 autogenerate 与迁移测试看到全部模型。
"""

from app.db.base import Base
from app.models.account import AuthIdentity, AuthToken, User
from app.models.economy import CoinLedger, Inventory, Item
from app.models.event import EventLog
from app.models.pet import CareLog, Pet, PetState
from app.models.record import Badge, DiaryEntry, UserBadge
from app.models.saving import SavingGoal, SavingRecord
from app.models.task import TaskDef, TaskProgress

ALL_MODELS = (
    User,
    AuthIdentity,
    AuthToken,
    Pet,
    PetState,
    CareLog,
    Item,
    Inventory,
    CoinLedger,
    TaskDef,
    TaskProgress,
    SavingGoal,
    SavingRecord,
    Badge,
    UserBadge,
    DiaryEntry,
    EventLog,
)
"""V1 全部核心表对应的模型（共 17 张）。"""

__all__ = [
    "Base",
    "ALL_MODELS",
    "User",
    "AuthIdentity",
    "AuthToken",
    "Pet",
    "PetState",
    "CareLog",
    "Item",
    "Inventory",
    "CoinLedger",
    "TaskDef",
    "TaskProgress",
    "SavingGoal",
    "SavingRecord",
    "Badge",
    "UserBadge",
    "DiaryEntry",
    "EventLog",
]
