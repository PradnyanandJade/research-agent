from fastapi import APIRouter, Response, status

from app.core.dependencies import CurrentUser, DatabaseSession
from app.modules.conversations.dependencies import OwnedConversation
from app.modules.conversations.schemas import (
    ConversationCreate,
    ConversationRead,
    ConversationUpdate,
)
from app.modules.conversations.services import ConversationService
from app.database.models.conversation import Conversation

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("", response_model=list[ConversationRead])
async def list_conversations(
    db: DatabaseSession,
    current_user: CurrentUser,
) -> list[Conversation]:
    return await ConversationService(db).list_for_user(current_user)


@router.post(
    "",
    response_model=ConversationRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_conversation(
    payload: ConversationCreate,
    db: DatabaseSession,
    current_user: CurrentUser,
) -> Conversation:
    return await ConversationService(db).create(current_user, payload.title)


@router.get("/{conversation_id}", response_model=ConversationRead)
async def get_conversation(
    conversation: OwnedConversation,
) -> Conversation:
    return conversation


@router.patch("/{conversation_id}", response_model=ConversationRead)
async def update_conversation(
    payload: ConversationUpdate,
    conversation: OwnedConversation,
    db: DatabaseSession,
) -> Conversation:
    return await ConversationService(db).update(conversation, payload.title)


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation: OwnedConversation,
    db: DatabaseSession,
) -> Response:
    await ConversationService(db).delete(conversation)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
