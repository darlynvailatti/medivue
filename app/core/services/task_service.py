from datetime import UTC, datetime
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.dtos.tasks import TaskCreateDTO, TaskDTO, TaskListDTO, TaskUpdateDTO
from app.core.models.task import Tag, Task, task_tags


class TaskService:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, dto: TaskCreateDTO) -> TaskDTO:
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
        return self._task_to_dto(task)

    def list_tasks(
        self,
        completed: Optional[bool] = None,
        priority: Optional[int] = None,
        tags_csv: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
    ) -> TaskListDTO:
        q = (
            select(Task)
            .where(Task.deleted_at.is_(None))
            .order_by(Task.created_at.desc())
        )
        if completed is not None:
            q = q.where(Task.completed == completed)
        if priority is not None:
            q = q.where(Task.priority == priority)
        if tags_csv:
            tag_names = [t.strip() for t in tags_csv.split(",") if t.strip()]
            if tag_names:
                subq = (
                    select(task_tags.c.task_id)
                    .join(Tag, Tag.id == task_tags.c.tag_id)
                    .where(Tag.name.in_(tag_names))
                )
                q = q.where(Task.id.in_(subq))
        count_stmt = select(func.count()).select_from(q.subquery())
        total = self._session.scalar(count_stmt) or 0
        q = q.limit(limit).offset(offset)
        rows = self._session.scalars(q).unique().all()
        return TaskListDTO(total=total, tasks=[self._task_to_dto(t) for t in rows])

    def get_by_id(self, task_id: int) -> Optional[TaskDTO]:
        task = self._session.get(Task, task_id)
        if task is None or task.deleted_at is not None:
            return None
        return self._task_to_dto(task)

    def update(self, task_id: int, dto: TaskUpdateDTO) -> Optional[TaskDTO]:
        task = self._session.get(Task, task_id)
        if task is None or task.deleted_at is not None:
            return None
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

    def delete(self, task_id: int) -> bool:
        task = self._session.get(Task, task_id)
        if task is None or task.deleted_at is not None:
            return False
        task.deleted_at = datetime.utcnow()
        self._session.commit()
        return True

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
