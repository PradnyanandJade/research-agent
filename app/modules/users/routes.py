from fastapi import APIRouter

from app.core.dependencies import DatabaseSession
from app.database.models.user import User
from app.modules.users.dependencies import CurrentUser
from app.modules.users.schemas import UserRead, UserUpdate
from app.modules.users.services import update_user_profile

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
async def get_my_profile(
    current_user: CurrentUser,
) -> User:
    return current_user


@router.patch("/me", response_model=UserRead)
async def update_my_profile(
    payload: UserUpdate,
    db: DatabaseSession,
    current_user: CurrentUser,
) -> User:
    return await update_user_profile(
        db,
        current_user,
        payload.full_name,
    )
