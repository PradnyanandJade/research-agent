# from sqlalchemy.orm import sessionmaker

# SessionLocal = sessionmaker(
#     autocommit=False, 
#     autoflush=False, 
#     bind=engine
# )

from app.database.connection import engine
from sqlalchemy.ext.asyncio import (async_sessionmaker)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
)