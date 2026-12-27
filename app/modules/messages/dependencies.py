import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.modules.conversations.dependencies import OwnedConversation
from app.core.dependencies import CurrentUser, DatabaseSession
from app.database.models.message import Message
from app.database.repositories.message_repository import MessageRepository


async def get_owned_message(
    message_id: uuid.UUID,
    conversation: OwnedConversation,
    db: DatabaseSession,
    current_user: CurrentUser,
) -> Message:
    message = await MessageRepository(db).get_owned(
        message_id,
        conversation.id,
        current_user.id,
    )
    if message is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found",
        )
    return message


OwnedMessage = Annotated[Message, Depends(get_owned_message)]
