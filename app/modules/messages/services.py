from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.conversation import Conversation
from app.database.models.message import Message
from app.database.repositories.message_repository import MessageRepository


class MessageService:
    def __init__(self, db: AsyncSession):
        self.repository = MessageRepository(db)
        self.db = db

    async def list_for_conversation(
        self, conversation: Conversation
    ) -> list[Message]:
        return await self.repository.list_for_conversation(
            conversation.id,
            conversation.user_id,
        )

    async def create(
        self, conversation: Conversation, content: str
    ) -> Message:
        message = Message(
            conversation_id=conversation.id,
            role="user",
            content=content,
        )
        conversation.updated_at = datetime.now(timezone.utc)
        await self.repository.create(message)
        await self.db.commit()
        await self.db.refresh(message)
        return message

    async def delete(self, message: Message) -> None:
        await self.repository.delete(message)
        await self.db.commit()
