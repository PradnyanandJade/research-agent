from fastapi import APIRouter, Response, status

from app.modules.conversations.dependencies import OwnedConversation
from app.core.dependencies import DatabaseSession
from app.database.models.message import Message
from app.modules.messages.dependencies import OwnedMessage
from app.modules.messages.schemas import MessageCreate, MessageRead
from app.modules.messages.services import MessageService

router = APIRouter(
    prefix="/conversations/{conversation_id}/messages",
    tags=["messages"],
)


@router.get("", response_model=list[MessageRead])
async def list_messages(
    conversation: OwnedConversation,
    db: DatabaseSession,
) -> list[Message]:
    return await MessageService(db).list_for_conversation(conversation)


@router.post(
    "",
    response_model=MessageRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_message(
    payload: MessageCreate,
    conversation: OwnedConversation,
    db: DatabaseSession,
) -> Message:
    return await MessageService(db).create(conversation, payload.content)


@router.delete(
    "/{message_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_message(
    message: OwnedMessage,
    db: DatabaseSession,
) -> Response:
    await MessageService(db).delete(message)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
