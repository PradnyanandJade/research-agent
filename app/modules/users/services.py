from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.user import User
from app.database.repositories.user_repository import UserRepository


async def update_user_profile(
    db: AsyncSession,
    user: User,
    full_name: str | None,
) -> User:
    user.full_name = full_name
    repository = UserRepository(db)
    await repository.update(user)
    await db.commit()
    await db.refresh(user)
    return user
