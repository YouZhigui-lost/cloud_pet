"""宠物服务：创建（含初始状态）、列表、当前宠物、切换当前宠物。

规则来源：
- 每个账号最多 2 只；用户自行创建只允许 1 只，第 2 只只能由后续账号合并流程产生（PRD 5.6）；
- 初始状态 饥饿 60 / 清洁 80 / 心情 80 / 健康 100 / 亲密度 20（PRD 5.1.1），
  框架阶段作为常量，后续由配置接口下发；
- 创建宠物与更新 `users.current_pet_id` 在同一事务内完成。
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.core.errors import AppError, ErrorCode
from app.core.logging import get_logger
from app.core.time_utils import utc_now
from app.models import Pet, PetState, User
from app.schemas.pet import PetCreateRequest, PetListItem, PetOut

logger = get_logger("app.services.pet")


class PetService:
    """宠物相关业务。"""

    MAX_PETS_PER_USER: int = 2
    """一个账号最多 2 只宠物（仅账号合并时出现，PRD 5.6）。"""

    MAX_PETS_SELF_CREATED: int = 1
    """用户自行创建只允许 1 只；第 2 只只能由账号合并流程创建。"""

    INITIAL_STATE: dict[str, int] = {
        "hunger": 60,
        "cleanliness": 80,
        "mood": 80,
        "health": 100,
        "intimacy": 20,
    }
    """新宠物初始状态（PRD 5.1.1）。"""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.max_pets_per_user = get_settings().max_pets_per_user

    # ------------------------------------------------------------------ 查询

    def _owned_pets_query(self, user: User):
        """当前用户未删除的宠物，按创建顺序排列。"""
        return (
            select(Pet)
            .where(Pet.owner_user_id == user.id, Pet.deleted_at.is_(None))
            .order_by(Pet.id.asc())
        )

    def list_pets(self, user: User) -> list[PetListItem]:
        """宠物列表（最多 2 条，不分页）。"""
        pets = self.db.scalars(self._owned_pets_query(user)).all()
        return [
            PetListItem.model_validate(pet).model_copy(
                update={"is_current": pet.id == user.current_pet_id}
            )
            for pet in pets
        ]

    def get_current(self, user: User) -> PetOut:
        """当前宠物（含状态）；没有宠物或当前宠物已不存在时返回 40401。"""
        if user.current_pet_id is None:
            raise AppError(ErrorCode.NO_CURRENT_PET)
        pet = self.db.scalar(
            self._owned_pets_query(user)
            .where(Pet.id == user.current_pet_id)
            .options(joinedload(Pet.state))
        )
        if pet is None:
            raise AppError(ErrorCode.NO_CURRENT_PET)
        return self._to_out(pet, user)

    # ------------------------------------------------------------------ 写操作

    def create(self, user: User, dto: PetCreateRequest) -> PetOut:
        """创建宠物。

        校验数量上限；同一事务写入 pets、pet_states，并在用户无当前宠物时设为当前宠物。
        """
        count = self.db.scalar(
            select(func.count())
            .select_from(Pet)
            .where(Pet.owner_user_id == user.id, Pet.deleted_at.is_(None))
        )
        self._ensure_pet_limit(count or 0, allow_second=False)

        now = utc_now()
        pet = Pet(
            owner_user_id=user.id,
            name=dto.name,
            species=dto.species.value,
            gender=dto.gender.value,
            birthday=dto.birthday,
            appearance=dict(dto.appearance),
            worn_items={},
            appearance_kind="manual",
        )
        self.db.add(pet)
        self.db.flush()  # 取得 pet.id
        self.db.add(PetState(pet_id=pet.id, settled_at=now, **self.INITIAL_STATE))
        if user.current_pet_id is None:
            user.current_pet_id = pet.id
            user.updated_at = now
        self.db.commit()
        self.db.refresh(pet)
        logger.info("pet created: user_id=%s pet_id=%s", user.id, pet.id)
        return self._to_out(pet, user)

    def switch_current(self, user: User, pet_id: int) -> int:
        """切换当前宠物；pet 不属于当前用户时返回 40300。"""
        self.ensure_owned_pet(user, pet_id)
        user.current_pet_id = pet_id
        user.updated_at = utc_now()
        self.db.commit()
        return user.current_pet_id

    # ------------------------------------------------------------------ 校验与转换

    def _ensure_pet_limit(self, count: int, *, allow_second: bool) -> None:
        """校验宠物数量上限。用户自行创建只允许 1 只；合并流程可到上限（默认 2 只）。"""
        limit = self.max_pets_per_user if allow_second else self.MAX_PETS_SELF_CREATED
        if count >= limit:
            raise AppError(ErrorCode.PET_LIMIT_REACHED)

    def ensure_owned_pet(self, user: User, pet_id: int) -> Pet:
        """确认宠物属于当前用户且未删除：不存在或已删除抛 40400，属于他人抛 40300。"""
        pet = self.db.get(Pet, pet_id)
        if pet is None or pet.deleted_at is not None:
            raise AppError(ErrorCode.NOT_FOUND, "宠物不存在")
        if pet.owner_user_id != user.id:
            raise AppError(ErrorCode.FORBIDDEN, "不能操作别人的宠物")
        return pet

    def _to_out(self, pet: Pet, user: User) -> PetOut:
        """ORM 对象 → 响应模型（含状态；state 未加载时会触发一次懒加载）。"""
        out = PetOut.model_validate(pet)
        out.is_current = pet.id == user.current_pet_id
        return out
