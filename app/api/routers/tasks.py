from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import get_task_service
from app.api.mappers.tasks import (
    task_create_to_dto,
    task_list_dto_to_response,
    task_dto_to_response,
    task_update_to_dto,
)
from app.api.schemas.tasks import (
    TaskCreate,
    TaskListResponse,
    TaskResponse,
    TaskUpdate,
)
from app.core.services import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=201)
def create_task(
    payload: TaskCreate,
    task_service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    dto = task_create_to_dto(payload)
    result = task_service.create(dto)
    return task_dto_to_response(result)


@router.get("", response_model=TaskListResponse)
def list_tasks(
    task_service: TaskService = Depends(get_task_service),
    completed: bool | None = Query(None, description="Filter by completion status"),
    priority: int | None = Query(None, ge=1, le=5, description="Filter by priority"),
    tags: str | None = Query(None, description="Comma-separated tags (match any)"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> TaskListResponse:
    result = task_service.list_tasks(
        completed=completed,
        priority=priority,
        tags_csv=tags,
        limit=limit,
        offset=offset,
    )
    return task_list_dto_to_response(result)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    task_service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    result = task_service.get_by_id(task_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task_dto_to_response(result)


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    task_service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    dto = task_update_to_dto(payload)
    result = task_service.update(task_id, dto)
    if result is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task_dto_to_response(result)


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    task_service: TaskService = Depends(get_task_service),
) -> None:
    deleted = task_service.delete(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
