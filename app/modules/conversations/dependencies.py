import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.core.dependencies import CurrentUser, DatabaseSession
from app.database.models.conversation import Conversation
from app.database.repositories.conversation_repository import ConversationRepository


async def get_owned_conversation(
    conversation_id: uuid.UUID,
    db: DatabaseSession,
    current_user: CurrentUser,
) -> Conversation:
    conversation = await ConversationRepository(db).get_owned(
        conversation_id,
        current_user.id,
    )
    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
    return conversation


OwnedConversation = Annotated[
    Conversation,
    Depends(get_owned_conversation),
]
