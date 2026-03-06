from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass(frozen=True)
class TaskCreateDTO:
    title: str
    description: Optional[str]
    priority: int
    due_date: Optional[date]
    tags: Optional[list[str]]


@dataclass(frozen=True)
class TaskUpdateDTO:
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[int] = None
    due_date: Optional[date] = None
    tags: Optional[list[str]] = None
    completed: Optional[bool] = None


@dataclass(frozen=True)
class TaskDTO:
    id: int
    title: str
    description: Optional[str]
    priority: int
    due_date: Optional[date]
    completed: bool
    tags: list[str]
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ListTasksRequestDTO:
    completed: Optional[bool] = None
    priority: Optional[int] = None
    tags_csv: Optional[str] = None
    limit: int = 20
    offset: int = 0


@dataclass(frozen=True)
class TaskListDTO:
    total: int
    tasks: list[TaskDTO]
