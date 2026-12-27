import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.ai.graph.workflow import build_research_workflow
from app.ai.llm.factory import LLMFactory
from app.ai.llm.providers import LLM_CONFIGS
from app.core.logging import setup_logging
from app.database.checkpointer import create_checkpointer, create_checkpointer_pool
from app.database.connection import engine
from app.database.init_db import init_db


setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting...")
    async with create_checkpointer_pool() as pool:
        checkpointer = create_checkpointer(pool)
        await checkpointer.setup()
        app.state.checkpointer = checkpointer
        try:
            llms = {
                provider: LLMFactory.create_llm(provider)
                for provider in LLM_CONFIGS
            }
            app.state.llms = llms
            app.state.research_workflows = {
                provider: build_research_workflow(
                    provider,
                    checkpointer=checkpointer,
                    llm=llm,
                )
                for provider, llm in llms.items()
            }
            await init_db()
            logger.info("Application started successfully")
            yield
        finally:
            for state_key in ("research_workflows", "llms", "checkpointer"):
                if hasattr(app.state, state_key):
                    delattr(app.state, state_key)
            logger.info("Application shutting down...")
            await engine.dispose()


