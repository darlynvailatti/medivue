class TestCreateTaskValidation:
    async def test_valid_payload_passes_validation(self, client, valid_task_payload):
        response = await client.post("/tasks", json=valid_task_payload)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == valid_task_payload["title"]
        assert "id" in data
        assert data["tags"] == valid_task_payload["tags"]

    async def test_missing_title_returns_422(self, client, valid_task_payload):
        payload = {k: v for k, v in valid_task_payload.items() if k != "title"}
        response = await client.post("/tasks", json=payload)
        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Validation Failed"
        assert "title" in data["details"]

    async def test_empty_title_returns_422(self, client, valid_task_payload):
        response = await client.post("/tasks", json={**valid_task_payload, "title": ""})
        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Validation Failed"
        assert "title" in data["details"]

    async def test_whitespace_only_title_returns_422(self, client, valid_task_payload):
        response = await client.post("/tasks", json={**valid_task_payload, "title": "   "})
        assert response.status_code == 422
        data = response.json()
        assert "title" in data["details"]

    async def test_title_over_200_chars_returns_422(self, client, valid_task_payload):
        response = await client.post(
            "/tasks",
            json={**valid_task_payload, "title": "x" * 201},
        )
        assert response.status_code == 422
        data = response.json()
        assert "title" in data["details"]

    async def test_priority_below_range_returns_422(self, client, valid_task_payload):
        response = await client.post("/tasks", json={**valid_task_payload, "priority": 0})
        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Validation Failed"
        assert "priority" in data["details"]

    async def test_priority_above_range_returns_422(self, client, valid_task_payload):
        response = await client.post("/tasks", json={**valid_task_payload, "priority": 6})
        assert response.status_code == 422
        data = response.json()
        assert "priority" in data["details"]

    async def test_due_date_in_past_returns_422(self, client, valid_task_payload):
        response = await client.post(
            "/tasks",
            json={**valid_task_payload, "due_date": "2020-01-01"},
        )
        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Validation Failed"
        assert "due_date" in data["details"]

    async def test_priority_in_valid_range_accepted(self, client, valid_task_payload):
        for priority in (1, 3, 5):
            response = await client.post(
                "/tasks",
                json={**valid_task_payload, "priority": priority},
            )
            assert response.status_code == 201, f"priority={priority} should pass validation"


class TestValidationErrorShape:
    async def test_422_response_has_error_and_details(self, client):
        response = await client.post("/tasks", json={"title": ""})
        assert response.status_code == 422
        data = response.json()
        assert "error" in data
        assert data["error"] == "Validation Failed"
        assert "details" in data
        assert isinstance(data["details"], dict)


class TestUpdateTaskValidation:
    async def test_patch_invalid_priority_returns_422(self, client):
        response = await client.patch("/tasks/1", json={"priority": 0})
        assert response.status_code == 422
        data = response.json()
        assert "priority" in data["details"]

    async def test_patch_priority_above_range_returns_422(self, client):
        response = await client.patch("/tasks/1", json={"priority": 10})
        assert response.status_code == 422
        assert "priority" in response.json()["details"]

    async def test_patch_empty_title_returns_422(self, client):
        response = await client.patch("/tasks/1", json={"title": ""})
        assert response.status_code == 422
        assert "title" in response.json()["details"]

    async def test_patch_due_date_in_past_returns_422(self, client):
        response = await client.patch("/tasks/1", json={"due_date": "2020-01-01"})
        assert response.status_code == 422
        assert "due_date" in response.json()["details"]


class TestPatchPartialUpdate:
    async def test_patch_only_completed_updates_only_that_field(self, client, valid_task_payload):
        create = await client.post("/tasks", json=valid_task_payload)
        assert create.status_code == 201
        task_id = create.json()["id"]
        patch = await client.patch(f"/tasks/{task_id}", json={"completed": True})
        assert patch.status_code == 200
        get_resp = await client.get(f"/tasks/{task_id}")
        assert get_resp.status_code == 200
        data = get_resp.json()
        assert data["completed"] is True
        assert data["title"] == valid_task_payload["title"]
        assert data["description"] == valid_task_payload["description"]
        assert data["priority"] == valid_task_payload["priority"]
        assert data["due_date"] == valid_task_payload["due_date"]
        assert data["tags"] == valid_task_payload["tags"]

    async def test_patch_only_priority_leaves_other_fields_unchanged(self, client, valid_task_payload):
        create = await client.post("/tasks", json=valid_task_payload)
        assert create.status_code == 201
        task_id = create.json()["id"]
        patch = await client.patch(f"/tasks/{task_id}", json={"priority": 1})
        assert patch.status_code == 200
        get_resp = await client.get(f"/tasks/{task_id}")
        assert get_resp.status_code == 200
        data = get_resp.json()
        assert data["priority"] == 1
        assert data["title"] == valid_task_payload["title"]
        assert data["completed"] is False
        assert data["tags"] == valid_task_payload["tags"]


class TestListTasksFilterLogic:
    async def test_priority_filter_returns_only_matching_tasks(self, client, valid_task_payload):
        await client.post("/tasks", json={**valid_task_payload, "title": "Low", "priority": 1})
        r3 = await client.post("/tasks", json={**valid_task_payload, "title": "Mid", "priority": 3})
        await client.post("/tasks", json={**valid_task_payload, "title": "High", "priority": 5})
        response = await client.get("/tasks", params={"priority": 3})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["tasks"]) == 1
        assert data["tasks"][0]["priority"] == 3
        assert data["tasks"][0]["title"] == "Mid"
        assert data["tasks"][0]["id"] == r3.json()["id"]

    async def test_priority_filter_with_no_match_returns_empty(self, client, valid_task_payload):
        await client.post("/tasks", json={**valid_task_payload, "title": "Only 3", "priority": 3})
        response = await client.get("/tasks", params={"priority": 5})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["tasks"] == []

    async def test_no_filter_returns_all_tasks(self, client, valid_task_payload):
        await client.post("/tasks", json={**valid_task_payload, "title": "A", "priority": 1})
        await client.post("/tasks", json={**valid_task_payload, "title": "B", "priority": 5})
        response = await client.get("/tasks")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["tasks"]) == 2
        titles = {t["title"] for t in data["tasks"]}
        assert titles == {"A", "B"}

    async def test_tags_filter_returns_tasks_with_any_tag(self, client, valid_task_payload):
        r1 = await client.post("/tasks", json={**valid_task_payload, "title": "Work only", "tags": ["work"]})
        r2 = await client.post("/tasks", json={**valid_task_payload, "title": "Urgent only", "tags": ["urgent"]})
        r3 = await client.post("/tasks", json={**valid_task_payload, "title": "Both", "tags": ["work", "urgent"]})
        response = await client.get("/tasks", params={"tags": "work"})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        ids = {t["id"] for t in data["tasks"]}
        assert ids == {r1.json()["id"], r3.json()["id"]}
        response2 = await client.get("/tasks", params={"tags": "work,urgent"})
        assert response2.status_code == 200
        data2 = response2.json()
        assert data2["total"] == 3
        assert {t["id"] for t in data2["tasks"]} == {r1.json()["id"], r2.json()["id"], r3.json()["id"]}

    async def test_tags_filter_with_no_match_returns_empty(self, client, valid_task_payload):
        await client.post("/tasks", json={**valid_task_payload, "title": "Other", "tags": ["other"]})
        response = await client.get("/tasks", params={"tags": "work"})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["tasks"] == []


class TestListTasksQueryValidation:
    async def test_priority_below_range_returns_422(self, client):
        response = await client.get("/tasks", params={"priority": 0})
        assert response.status_code == 422

    async def test_priority_above_range_returns_422(self, client):
        response = await client.get("/tasks", params={"priority": 6})
        assert response.status_code == 422

    async def test_valid_priority_in_query_accepted(self, client):
        response = await client.get("/tasks", params={"priority": 3})
        assert response.status_code == 200

    async def test_limit_below_one_returns_422(self, client):
        response = await client.get("/tasks", params={"limit": 0})
        assert response.status_code == 422

    async def test_limit_above_100_returns_422(self, client):
        response = await client.get("/tasks", params={"limit": 101})
        assert response.status_code == 422

    async def test_offset_negative_returns_422(self, client):
        response = await client.get("/tasks", params={"offset": -1})
        assert response.status_code == 422
