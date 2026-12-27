import logging
from sqlalchemy import text
from app.database.connection import engine

logger = logging.getLogger(__name__)


async def init_db() -> None:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))

        logger.info("Database connection successful.")

    except Exception:
        logger.exception("Failed to connect to the database.")
        raise
