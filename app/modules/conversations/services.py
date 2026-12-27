from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.conversation import Conversation
from app.database.models.user import User
from app.database.repositories.conversation_repository import ConversationRepository


class ConversationService:
    def __init__(self, db: AsyncSession):
        self.repository = ConversationRepository(db)
        self.db = db

    async def list_for_user(self, user: User) -> list[Conversation]:
        return await self.repository.list_for_user(user.id)

    async def create(self, user: User, title: str) -> Conversation:
        conversation = Conversation(user_id=user.id, title=title)
        await self.repository.create(conversation)
        await self.db.commit()
        await self.db.refresh(conversation)
        return conversation

    async def update(
        self, conversation: Conversation, title: str
    ) -> Conversation:
        conversation.title = title
        await self.repository.update(conversation)
        await self.db.commit()
        await self.db.refresh(conversation)
        return conversation

    async def delete(self, conversation: Conversation) -> None:
        await self.repository.delete(conversation)
        await self.db.commit()
