# Backend

The backend is a FastAPI service. It exposes authenticated APIs for users,
conversations, research tasks, sources, agent activity, and reports. Research
tasks run through a LangGraph workflow and persist their results in PostgreSQL.

## Requirements

- Python 3.10 or newer
- `uv`
- PostgreSQL, reachable by both SQLAlchemy and the LangGraph checkpointer
- Keycloak
- Tavily and at least one supported LLM provider

The repository's `docker-compose.yml` starts Keycloak only. Start or provision
PostgreSQL separately.

## Configuration

Create a root `.env` file. Use real credentials locally and do not commit it.

```dotenv
DATABASE_URL=postgresql+asyncpg://USER:PASSWORD@localhost:5432/research_agent

OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL_NAME=your-openai-model
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL_NAME=your-groq-model
TAVILY_API_KEY=your-tavily-api-key

KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_REALM=research-agent
KEYCLOAK_AUDIENCE=research-agent-api
CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173"]
```

Both LLM keys and model names are currently required at startup. `TAVILY_API_KEY`
is optional for startup, but required to run research tasks. The Keycloak
audience must match the audience included in browser access tokens.

## Run locally

From the repository root:

```powershell
uv sync
docker compose up -d keycloak
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Once Keycloak and the API are configured, open the API documentation at
`http://localhost:8000/docs`.

Run the backend tests with:

```powershell
uv run python -m unittest discover -s tests
```

## API overview

All API routes require a Keycloak bearer access token.

| Area | Routes |
| --- | --- |
| Authentication and profile | `GET /auth/me`, `/users/me` |
| Conversations and messages | `/conversations`, `/conversations/{id}/messages` |
| Research tasks | `/research-tasks`, `/research-tasks/{id}`, `/research-tasks/{id}/run` |
| Sources and agent activity | `/research-tasks/{id}/sources`, `/research-tasks/{id}/agent-logs` |
| Reports | `/reports` |

The API verifies token signature, issuer, audience, and expiry using Keycloak's
JWKS endpoint. Data access is scoped to the authenticated user. For endpoint
schemas and response examples, use the interactive API docs.

## Workflow and persistence

The workflow plans a query, researches it with Tavily, analyzes evidence, writes
a report, and reviews it. It can perform up to two revisions. Task results,
sources, agent logs, and reports are persisted in PostgreSQL.

Tasks currently execute as FastAPI background tasks. They may not survive an
API process restart; use a durable worker queue for production deployments.
