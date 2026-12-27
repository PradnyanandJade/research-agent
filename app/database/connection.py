# from sqlalchemy import create_engine
# from app.core.config import settings 

# engine = create_engine(
#     url=settings.DATABASE_URL,
#     pool_pre_ping=True
# )



from sqlalchemy.ext.asyncio import (
    create_async_engine
)

from app.core.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)