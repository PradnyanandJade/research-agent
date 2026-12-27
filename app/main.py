from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.modules.agent_logs.routes import router as agent_logs_router
from app.modules.auth.routes import router as auth_router
from app.modules.conversations.routes import router as conversations_router
from app.core.lifespan import lifespan
from app.modules.messages.routes import router as messages_router
from app.modules.reports.routes import router as reports_router
from app.modules.research_sources.routes import router as research_sources_router
from app.modules.research_tasks.routes import router as research_tasks_router
from app.modules.users.routes import router as users_router

app = FastAPI(
    title="Multi-Agent Research System",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(conversations_router)
app.include_router(messages_router)
app.include_router(research_tasks_router)
app.include_router(research_sources_router)
app.include_router(reports_router)
app.include_router(agent_logs_router)