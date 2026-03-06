# MediVue Task Management API

## Setup

### Install uv

Install [uv](https://docs.astral.sh/uv/) (macOS/Linux):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Or with Homebrew: `brew install uv`.

### Install dependencies

From the project root (with Python 3.13 available, e.g. via pyenv):

```bash
uv sync
```

This creates a `.venv`, resolves dependencies, and installs the project in editable mode. To only create the venv and lock file without installing:

```bash
uv venv
uv lock
uv sync
```

### Run the API

```bash
uv run uvicorn app.main:app --reload
```

### Run tests

```bash
uv run pytest
```
