from app.api.schemas.tasks import TaskCreate, TaskListResponse, TaskResponse, TaskUpdate
from app.core.dtos.tasks import TaskCreateDTO, TaskDTO, TaskListDTO, TaskUpdateDTO


def task_create_to_dto(payload: TaskCreate) -> TaskCreateDTO:
    return TaskCreateDTO(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        due_date=payload.due_date,
        tags=payload.tags,
    )


def task_update_to_dto(payload: TaskUpdate) -> TaskUpdateDTO:
    data = payload.model_dump(exclude_unset=True)
    return TaskUpdateDTO(
        title=data.get("title"),
        description=data.get("description"),
        priority=data.get("priority"),
        due_date=data.get("due_date"),
        tags=data.get("tags"),
        completed=data.get("completed"),
    )


def task_dto_to_response(dto: TaskDTO) -> TaskResponse:
    return TaskResponse(
        id=dto.id,
        title=dto.title,
        description=dto.description,
        priority=dto.priority,
        due_date=dto.due_date,
        completed=dto.completed,
        tags=dto.tags,
        created_at=dto.created_at,
        updated_at=dto.updated_at,
    )


def task_list_dto_to_response(dto: TaskListDTO) -> TaskListResponse:
    return TaskListResponse(
        total=dto.total,
        tasks=[task_dto_to_response(t) for t in dto.tasks],
    )
