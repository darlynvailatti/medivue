from fastapi import APIRouter, HTTPException, Query

from app.api.schemas.tasks import (
    TaskCreate,
    TaskListResponse,
    TaskResponse,
    TaskUpdate,
)

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=201)
def create_task(payload: TaskCreate) -> TaskResponse:
    # TODO: get DB session, create task and tag associations, commit, return TaskResponse
    raise HTTPException(status_code=501, detail="Not implemented")


@router.get("", response_model=TaskListResponse)
def list_tasks(
    completed: bool | None = Query(None, description="Filter by completion status"),
    priority: int | None = Query(None, ge=1, le=5, description="Filter by priority"),
    tags: str | None = Query(None, description="Comma-separated tags (match any)"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> TaskListResponse:
    # TODO: get DB session, build query with filters (completed, priority, tags CSV), count total, paginate, return TaskListResponse
    return TaskListResponse(total=0, tasks=[])


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int) -> TaskResponse:
    # TODO: get DB session, fetch task by id (exclude soft-deleted), 404 if not found, return TaskResponse
    raise HTTPException(status_code=501, detail="Not implemented")


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, payload: TaskUpdate) -> TaskResponse:
    # TODO: get DB session, fetch task (exclude soft-deleted), 404 if not found; apply only provided fields; update tag associations if tags provided; commit; return TaskResponse
    raise HTTPException(status_code=501, detail="Not implemented")


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int) -> None:
    # TODO: get DB session, soft-delete task (set deleted_at), 404 if not found or already deleted, commit
    raise HTTPException(status_code=501, detail="Not implemented")
