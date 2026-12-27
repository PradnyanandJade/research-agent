from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import AsyncConnectionPool
from sqlalchemy.engine import make_url

from app.core.config import settings


def create_checkpointer_pool() -> AsyncConnectionPool:
    connection_url = make_url(settings.DATABASE_URL).set(
        drivername="postgresql"
    )
    return AsyncConnectionPool(
        conninfo=connection_url.render_as_string(hide_password=False),
        min_size=1,
        max_size=10,
        open=False,
        kwargs={"autocommit": True, "prepare_threshold": 0},
    )


def create_checkpointer(pool: AsyncConnectionPool) -> AsyncPostgresSaver:
    return AsyncPostgresSaver(pool)