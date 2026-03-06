import os
from datetime import date, timedelta
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

os.environ.setdefault("DATABASE_URL", "sqlite:///file:medivue_test?mode=memory&cache=shared")

from app.api.main import app
from app.core.database import engine
from app.core.models import Base


def _clear_tables():
    with engine.connect() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(text(f"DELETE FROM {table.name}"))
        conn.commit()


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    Base.metadata.create_all(bind=engine)
    _clear_tables()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.fixture
def valid_task_payload() -> dict:
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    return {
        "title": "A valid task",
        "description": "Optional",
        "priority": 3,
        "due_date": tomorrow,
        "tags": ["work", "urgent"],
    }
