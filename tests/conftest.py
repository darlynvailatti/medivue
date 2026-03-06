from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app.api.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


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
