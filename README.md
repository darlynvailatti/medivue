# MediVue Task Management API

REST API for managing tasks with filtering, tagging, and deadlines. Built with FastAPI, PostgreSQL, and a layered architecture (api / core).

## Project layout

```
medivue/
├── app/
│   ├── api/                    # HTTP / FastAPI layer
│   │   ├── main.py             # App entry, lifespan, exception handlers
│   │   ├── dependencies.py     # DI (e.g. get_task_service, DB session)
│   │   ├── routers/            # Route modules (e.g. tasks)
│   │   ├── schemas/            # Pydantic request/response models
│   │   ├── mappers/             # API schemas ↔ core DTOs (e.g. TaskMapper)
│   │   └── exceptions/          # Validation/HTTP/NotFound handlers
│   └── core/                   # Business and persistence layer
│       ├── config.py            # Settings (from .env)
│       ├── database.py          # SQLAlchemy engine/session
│       ├── dtos/                # Data transfer objects (create, update, list)
│       ├── exceptions/          # Domain errors (e.g. NotFoundError)
│       ├── models/              # SQLAlchemy models (Task, Tag, etc.)
│       └── services/            # Business logic (e.g. TaskService)
├── tests/
│   ├── conftest.py             # Pytest fixtures (client, DB)
│   ├── api/                    # API (HTTP) tests
│   └── core/                   # Core / service tests
├── .env-sample                 # Example env vars (copy to .env)
├── run.sh                      # Run API and PostgreSQL via Docker Compose
├── docker-compose.yml
├── Dockerfile
└── pyproject.toml
```

## Setup

### Prerequisites

- Python 3.13+ (e.g. via [pyenv](https://github.com/pyenv/pyenv) and `.python-version`)
- [uv](https://docs.astral.sh/uv/) for dependency management

### Environment

The app reads configuration from a `.env` file in the project root. Create it from the sample:

```bash
cp .env-sample .env
```

Edit `.env` to set `DATABASE_URL`, `LOG_LEVEL`, and any other variables as needed. See `.env-sample` for the list of supported options.

### Install uv

macOS/Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Or: `brew install uv`.

### Install dependencies

From the project root:

```bash
uv sync
```

### Run the API

From the project root:

```bash
./run.sh
```

This starts the API and PostgreSQL via Docker Compose. API and docs: http://localhost:8000 and http://localhost:8000/docs.

For local development without Docker (e.g. with a separate DB), use:

```bash
uv run uvicorn app.api.main:app --reload
```

Set `DATABASE_URL` in `.env` for local runs.

### Run tests

```bash
uv run pytest
```

The API test suite uses **pytest** and **httpx** (async client with ASGITransport) to call the FastAPI app. Tests live under `tests/api/` (HTTP) and `tests/core/` (service layer).

---

## API overview

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/tasks` | Create a task (title required; priority 1–5, due date, tags optional). |
| `GET` | `/tasks` | List tasks with optional filters: `completed`, `priority`, `tags` (CSV), and pagination `limit`/`offset`. |
| `GET` | `/tasks/{id}` | Get a task by ID. 404 if not found or soft-deleted. |
| `PATCH` | `/tasks/{id}` | Partially update a task. Only provided fields are updated. |
| `DELETE` | `/tasks/{id}` | Soft-delete a task (sets `deleted_at`). 404 if not found or already deleted. |

Validation errors return `422` with body: `{"error": "Validation Failed", "details": {"field": "message"}}`.  
The API is fully documented in **Swagger** at `/docs` (request/response schemas, query params, and examples).

---

## Design decisions

### Tagging: join table vs JSONB/ARRAY

Tags are stored in a normalised **join table** (`tags` + `task_tags`). Tasks and tags are many-to-many. This gives:

- Normalised data and easy referential integrity.
- Simple filtering (“tasks that have any of these tags”) and indexing.
- Room to add tag metadata later without schema hacks.

PostgreSQL `JSONB` or `ARRAY` would avoid joins but make “has any of these tags” queries and indexing more awkward; the join table was chosen for clarity and flexibility.

### Soft delete vs hard delete

**Soft delete** is used: `DELETE /tasks/{id}` sets `deleted_at` and does not remove the row. List and get ignore soft-deleted tasks. Benefits:

- Recovery and audit: data can be restored or inspected.
- No accidental permanent loss from a single delete call.
- Simpler to add “trash” or “restore” later.

Hard delete would free space and simplify backups; for this API, soft delete was preferred for safety and future features.

---

## Production readiness

Improvements to consider before production:

- **Migrations**: Replace `Base.metadata.create_all` with [Alembic](https://alembic.sqlalchemy.org/) (or similar) for versioned schema changes and safe rollbacks.
- **Config**: Keep using env-based config (e.g. `DATABASE_URL`); add secrets management and per-environment settings as needed.
- **Health check**: Add a `/health` (or `/ready`) endpoint for load balancers and orchestration.
- **Logging**: Use structured logging (e.g. `structlog`) and correlation IDs for request tracing.
- **Auth**: Add authentication (e.g. API keys, JWT) and authorisation if tasks are per-user or per-tenant.
- **Rate limiting**: Protect the API with rate limiting (e.g. slowapi or a reverse proxy).
- **Caching**: Optional caching for heavy list/filter queries (e.g. Redis) if read load grows.
