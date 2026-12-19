"""用户服务：获取当前用户信息、切换当前宠物。"""

from sqlalchemy.orm import Session

from app.models import User
from app.schemas.auth import UserOut
from app.services.pet_service import PetService


class UserService:
    """用户相关业务。"""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_me(self, user: User) -> UserOut:
        """当前用户信息。"""
        return UserOut.model_validate(user)

    def switch_current_pet(self, user: User, pet_id: int) -> int:
        """切换当前宠物：宠物归属校验委托给 PetService（不属于当前用户时返回 40300）。"""
        return PetService(self.db).switch_current(user, pet_id)
