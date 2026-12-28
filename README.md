# Research Agent
<img width="1373" height="921" alt="image" src="https://github.com/user-attachments/assets/bf62e8cf-2647-45fc-8882-8c24f0ed0aac" />


## Problem

Answering complex research questions takes time: evidence must be found,
compared, analyzed, and turned into a useful report. Research Agent automates
that workflow and keeps the sources and progress visible.

## What it does

- Breaks a question into a research plan.
- Searches for evidence, analyzes findings, and reviews a drafted report.
- Saves reports, sources, and agent activity for each research task.
- Supports OpenAI and Groq model providers.

## Screenshots 
<img width="1708" height="817" alt="image" src="https://github.com/user-attachments/assets/66b99b6d-ea24-44ee-ac9f-a29f07239cd8" />
<img width="1916" height="912" alt="image" src="https://github.com/user-attachments/assets/ad64ca9c-424b-4584-b2a1-14b10aba3c78" />
<img width="1897" height="902" alt="image" src="https://github.com/user-attachments/assets/d5a031bb-a596-4ff1-86fc-504bc61cee60" />

## Technology

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL
- **AI workflow:** LangGraph and LangChain, OpenAI or Groq, Tavily search
- **Authentication:** Keycloak, OAuth 2.0 / OpenID Connect
- **Frontend:** React, TypeScript, Vite, `keycloak-js`

## Project layout

```text
app/          FastAPI API, database, and research workflow
frontend/     React application
migrations/   Alembic database migrations
tests/        Backend tests
docs/         Backend and frontend setup guides
```

## Quick start

First configure PostgreSQL and the API's root `.env`, then configure Keycloak
and `frontend/.env` as described in the guides. PostgreSQL must be started
separately; Compose starts Keycloak only.

```powershell
uv sync
docker compose up -d keycloak
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

In another terminal:

```powershell
cd frontend
npm install
npm run dev
```

See [Backend setup](docs/backend.md) and [Frontend setup](docs/frontend.md) for
the exact environment variables and commands.

## Notes

- Research tasks need a Tavily API key and a configured OpenAI or Groq provider.
- The current Keycloak Compose service is for local development. It does not
  start PostgreSQL.
- Research execution uses FastAPI background tasks; jobs are not durable across
  API restarts.
