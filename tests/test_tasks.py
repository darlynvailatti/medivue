class TestCreateTaskValidation:
    def test_valid_payload_passes_validation(self, client, valid_task_payload):
        response = client.post("/tasks", json=valid_task_payload)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == valid_task_payload["title"]
        assert "id" in data
        assert data["tags"] == valid_task_payload["tags"]

    def test_missing_title_returns_422(self, client, valid_task_payload):
        payload = {k: v for k, v in valid_task_payload.items() if k != "title"}
        response = client.post("/tasks", json=payload)
        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Validation Failed"
        assert "title" in data["details"]

    def test_empty_title_returns_422(self, client, valid_task_payload):
        response = client.post("/tasks", json={**valid_task_payload, "title": ""})
        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Validation Failed"
        assert "title" in data["details"]

    def test_whitespace_only_title_returns_422(self, client, valid_task_payload):
        response = client.post("/tasks", json={**valid_task_payload, "title": "   "})
        assert response.status_code == 422
        data = response.json()
        assert "title" in data["details"]

    def test_title_over_200_chars_returns_422(self, client, valid_task_payload):
        response = client.post(
            "/tasks",
            json={**valid_task_payload, "title": "x" * 201},
        )
        assert response.status_code == 422
        data = response.json()
        assert "title" in data["details"]

    def test_priority_below_range_returns_422(self, client, valid_task_payload):
        response = client.post("/tasks", json={**valid_task_payload, "priority": 0})
        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Validation Failed"
        assert "priority" in data["details"]

    def test_priority_above_range_returns_422(self, client, valid_task_payload):
        response = client.post("/tasks", json={**valid_task_payload, "priority": 6})
        assert response.status_code == 422
        data = response.json()
        assert "priority" in data["details"]

    def test_due_date_in_past_returns_422(self, client, valid_task_payload):
        response = client.post(
            "/tasks",
            json={**valid_task_payload, "due_date": "2020-01-01"},
        )
        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Validation Failed"
        assert "due_date" in data["details"]

    def test_priority_in_valid_range_accepted(self, client, valid_task_payload):
        for priority in (1, 3, 5):
            response = client.post(
                "/tasks",
                json={**valid_task_payload, "priority": priority},
            )
            assert response.status_code == 201, f"priority={priority} should pass validation"


class TestValidationErrorShape:
    def test_422_response_has_error_and_details(self, client):
        response = client.post("/tasks", json={"title": ""})
        assert response.status_code == 422
        data = response.json()
        assert "error" in data
        assert data["error"] == "Validation Failed"
        assert "details" in data
        assert isinstance(data["details"], dict)


class TestUpdateTaskValidation:
    def test_patch_invalid_priority_returns_422(self, client):
        response = client.patch("/tasks/1", json={"priority": 0})
        assert response.status_code == 422
        data = response.json()
        assert "priority" in data["details"]

    def test_patch_priority_above_range_returns_422(self, client):
        response = client.patch("/tasks/1", json={"priority": 10})
        assert response.status_code == 422
        assert "priority" in response.json()["details"]

    def test_patch_empty_title_returns_422(self, client):
        response = client.patch("/tasks/1", json={"title": ""})
        assert response.status_code == 422
        assert "title" in response.json()["details"]

    def test_patch_due_date_in_past_returns_422(self, client):
        response = client.patch("/tasks/1", json={"due_date": "2020-01-01"})
        assert response.status_code == 422
        assert "due_date" in response.json()["details"]


class TestListTasksQueryValidation:
    def test_priority_below_range_returns_422(self, client):
        response = client.get("/tasks", params={"priority": 0})
        assert response.status_code == 422

    def test_priority_above_range_returns_422(self, client):
        response = client.get("/tasks", params={"priority": 6})
        assert response.status_code == 422

    def test_valid_priority_in_query_accepted(self, client):
        response = client.get("/tasks", params={"priority": 3})
        assert response.status_code == 200

    def test_limit_below_one_returns_422(self, client):
        response = client.get("/tasks", params={"limit": 0})
        assert response.status_code == 422

    def test_limit_above_100_returns_422(self, client):
        response = client.get("/tasks", params={"limit": 101})
        assert response.status_code == 422

    def test_offset_negative_returns_422(self, client):
        response = client.get("/tasks", params={"offset": -1})
        assert response.status_code == 422
