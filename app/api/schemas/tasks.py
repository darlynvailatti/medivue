from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, field_validator


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: int = 3
    due_date: Optional[date] = None
    tags: Optional[list[str]] = None

    @field_validator("title")
    @classmethod
    def title_non_empty_max_200(cls, v: str) -> str:
        v = (v or "").strip()
        if not v:
            raise ValueError("Title is required and cannot be empty")
        if len(v) > 200:
            raise ValueError("Title must be at most 200 characters")
        return v

    @field_validator("priority")
    @classmethod
    def priority_range(cls, v: int) -> int:
        if v is None:
            return 3
        if not (1 <= v <= 5):
            raise ValueError("Must be between 1 and 5")
        return v

    @field_validator("due_date")
    @classmethod
    def due_date_not_past(cls, v: Optional[date]) -> Optional[date]:
        if v is None:
            return v
        if v < date.today():
            raise ValueError("Due date cannot be in the past")
        return v


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[int] = None
    due_date: Optional[date] = None
    tags: Optional[list[str]] = None
    completed: Optional[bool] = None

    @field_validator("title")
    @classmethod
    def title_non_empty_max_200(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty")
        if len(v) > 200:
            raise ValueError("Title must be at most 200 characters")
        return v

    @field_validator("priority")
    @classmethod
    def priority_range(cls, v: Optional[int]) -> Optional[int]:
        if v is None:
            return v
        if not (1 <= v <= 5):
            raise ValueError("Must be between 1 and 5")
        return v

    @field_validator("due_date")
    @classmethod
    def due_date_not_past(cls, v: Optional[date]) -> Optional[date]:
        if v is None:
            return v
        if v < date.today():
            raise ValueError("Due date cannot be in the past")
        return v


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    priority: int
    due_date: Optional[date] = None
    completed: bool = False
    tags: list[str] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    total: int
    tasks: list[TaskResponse]
