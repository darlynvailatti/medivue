import logging

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_task_service
from app.api.mappers.tasks import TaskMapper
from app.api.schemas.tasks import (
    TaskCreate,
    TaskListResponse,
    TaskResponse,
    TaskUpdate,
)
from app.core.dtos.tasks import ListTasksRequestDTO
from app.core.services import TaskService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    responses={422: {"description": "Validation error (invalid body or query params)"}},
)


@router.post(
    "",
    response_model=TaskResponse,
    status_code=201,
    summary="Create a task",
    description="Create a new task. Title is required; priority (1–5), due date (not in the past), and tags are optional.",
)
def create_task(
    payload: TaskCreate,
    task_service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    logger.debug("create_task title=%s", payload.title)
    dto = TaskMapper.create_to_dto(payload)
    result = task_service.create(dto)
    logger.debug("create_task created id=%s", result.id)
    return TaskMapper.dto_to_response(result)


@router.get(
    "",
    response_model=TaskListResponse,
    summary="List tasks",
    description="List tasks with optional filters (completed, priority, tags) and pagination (limit/offset).",
)
def list_tasks(
    task_service: TaskService = Depends(get_task_service),
    completed: bool | None = Query(None, description="Filter by completion status"),
    priority: int | None = Query(None, ge=1, le=5, description="Filter by priority"),
    tags: str | None = Query(None, description="Comma-separated tags (match any)"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> TaskListResponse:
    logger.debug(
        "list_tasks completed=%s priority=%s tags=%s limit=%s offset=%s",
        completed, priority, tags, limit, offset,
    )
    request = ListTasksRequestDTO(
        completed=completed,
        priority=priority,
        tags_csv=tags,
        limit=limit,
        offset=offset,
    )
    result = task_service.list_tasks(request)
    logger.debug("list_tasks total=%s", result.total)
    return TaskMapper.list_dto_to_response(result)


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get a task by ID",
    description="Return a single task by ID. Returns 404 if the task does not exist or was soft-deleted.",
    responses={404: {"description": "Task not found"}},
)
def get_task(
    task_id: int,
    task_service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    logger.debug("get_task task_id=%s", task_id)
    result = task_service.get_by_id(task_id)
    return TaskMapper.dto_to_response(result)


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update a task",
    description="Partially update a task. Only provided fields are updated. Returns 404 if the task does not exist or was soft-deleted.",
    responses={404: {"description": "Task not found"}},
)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    task_service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    logger.debug("update_task task_id=%s", task_id)
    dto = TaskMapper.update_to_dto(payload)
    result = task_service.update(task_id, dto)
    return TaskMapper.dto_to_response(result)


@router.delete(
    "/{task_id}",
    status_code=204,
    summary="Delete a task",
    description="Soft-delete a task (sets deleted_at). The task is no longer returned by list or get. Returns 404 if the task does not exist or was already deleted.",
    responses={404: {"description": "Task not found"}},
)
def delete_task(
    task_id: int,
    task_service: TaskService = Depends(get_task_service),
) -> None:
    logger.debug("delete_task task_id=%s", task_id)
    task_service.delete(task_id)
