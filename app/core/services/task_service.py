import logging
from datetime import UTC, datetime
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.dtos.tasks import ListTasksRequestDTO, TaskCreateDTO, TaskDTO, TaskListDTO, TaskUpdateDTO
from app.core.exceptions import NotFoundError
from app.core.models.task import Tag, Task, task_tags

logger = logging.getLogger(__name__)


class TaskService:
    """Service for task CRUD and listing. Excludes soft-deleted tasks from all reads."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, dto: TaskCreateDTO) -> TaskDTO:
        """Create a new task from the given DTO. Returns the created task DTO."""
        logger.debug("create title=%s priority=%s", dto.title, dto.priority)
        task = Task(
            title=dto.title,
            description=dto.description,
            priority=dto.priority,
            due_date=dto.due_date,
            completed=False,
            tag_list=self._get_or_create_tags(dto.tags or []),
        )
        self._session.add(task)
        self._session.commit()
        self._session.refresh(task)
        result = self._task_to_dto(task)
        logger.debug("create created id=%s", result.id)
        return result

    def list_tasks(self, request: ListTasksRequestDTO) -> TaskListDTO:
        """List non-deleted tasks with optional filters and pagination. tags_csv matches tasks that have any of the given tags."""
        logger.debug(
            "list_tasks completed=%s priority=%s limit=%s offset=%s",
            request.completed, request.priority, request.limit, request.offset,
        )
        q = (
            select(Task)
            .where(Task.deleted_at.is_(None))
            .order_by(Task.created_at.desc())
        )
        if request.completed is not None:
            q = q.where(Task.completed == request.completed)
        if request.priority is not None:
            q = q.where(Task.priority == request.priority)
        tag_names = self._parse_tag_names(request.tags_csv)
        if tag_names:
            subq = (
                select(task_tags.c.task_id)
                .join(Tag, Tag.id == task_tags.c.tag_id)
                .where(Tag.name.in_(tag_names))
            )
            q = q.where(Task.id.in_(subq))
        count_stmt = select(func.count()).select_from(q.subquery())
        total = self._session.scalar(count_stmt) or 0
        q = q.limit(request.limit).offset(request.offset)
        rows = self._session.scalars(q).unique().all()
        logger.debug("list_tasks total=%s returned=%s", total, len(rows))
        return TaskListDTO(total=total, tasks=[self._task_to_dto(t) for t in rows])

    def get_by_id(self, task_id: int) -> TaskDTO:
        """Return the task DTO. Raises NotFoundError if the task does not exist or is soft-deleted."""
        logger.debug("get_by_id task_id=%s", task_id)
        task = self._get_active_task(task_id)
        if task is None:
            raise NotFoundError("task", task_id)
        return self._task_to_dto(task)

    def update(self, task_id: int, dto: TaskUpdateDTO) -> TaskDTO:
        """Partially update a task by id; only non-None DTO fields are applied. Raises NotFoundError if the task does not exist or is soft-deleted."""
        logger.debug("update task_id=%s", task_id)
        task = self._get_active_task(task_id)
        if task is None:
            raise NotFoundError("task", task_id)
        if dto.title is not None:
            task.title = dto.title
        if dto.description is not None:
            task.description = dto.description
        if dto.priority is not None:
            task.priority = dto.priority
        if dto.due_date is not None:
            task.due_date = dto.due_date
        if dto.completed is not None:
            task.completed = dto.completed
        if dto.tags is not None:
            task.tag_list = self._get_or_create_tags(dto.tags)

        task.updated_at = datetime.now(UTC)
        self._session.commit()
        self._session.refresh(task)
        return self._task_to_dto(task)

    def delete(self, task_id: int) -> None:
        """Soft-delete the task by id. Raises NotFoundError if the task does not exist or is already deleted."""
        logger.debug("delete task_id=%s", task_id)
        task = self._get_active_task(task_id)
        if task is None:
            raise NotFoundError("task", task_id)
        task.deleted_at = datetime.now(UTC)
        self._session.commit()

    def _get_active_task(self, task_id: int) -> Optional[Task]:
        task = self._session.get(Task, task_id)
        if task is None or task.deleted_at is not None:
            return None
        return task

    def _parse_tag_names(self, tags_csv: Optional[str]) -> list[str]:
        if not tags_csv:
            return []
        return [t.strip() for t in tags_csv.split(",") if t.strip()]

    def _get_or_create_tags(self, names: list[str]) -> list[Tag]:
        if not names:
            return []
        result = []
        for name in names:
            name = (name or "").strip()
            if not name:
                continue
            tag = self._session.scalar(select(Tag).where(Tag.name == name))
            if tag is None:
                tag = Tag(name=name)
                self._session.add(tag)
                self._session.flush()
            result.append(tag)
        return result

    def _task_to_dto(self, task: Task) -> TaskDTO:
        return TaskDTO(
            id=task.id,
            title=task.title,
            description=task.description,
            priority=task.priority,
            due_date=task.due_date,
            completed=task.completed,
            tags=[t.name for t in task.tag_list],
            created_at=task.created_at,
            updated_at=task.updated_at,
        )
