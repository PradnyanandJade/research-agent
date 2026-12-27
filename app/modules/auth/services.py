from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.user import User
from app.database.repositories.user_repository import UserRepository


async def get_or_create_user(
    db: AsyncSession,
    token_data: dict,
) -> User:

    user_repo = UserRepository(db)

    user = await user_repo.get_by_keycloak_sub(
        token_data["sub"]
    )

    if user:
        return user

    email = token_data.get("email")
    if not isinstance(email, str) or not email.strip():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="An email address is required to create a user profile",
        )

    existing_email_user = await user_repo.get_by_email(email)
    if existing_email_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This email address is already associated with another account",
        )

    user = User(
        keycloak_sub=token_data["sub"],
        email=email,
        full_name=token_data.get("name"),
    )

    try:
        await user_repo.create(user)
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        user = await user_repo.get_by_keycloak_sub(token_data["sub"])
        if user is not None:
            return user
        if await user_repo.get_by_email(email) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This email address is already associated with another account",
            ) from exc
        raise

    await db.refresh(user)

    return user