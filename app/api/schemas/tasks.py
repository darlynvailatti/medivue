from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class TaskCreate(BaseModel):
    """Request body for creating a task."""

    title: str = Field(..., min_length=1, max_length=200, description="Task title (required, max 200 chars)")
    description: Optional[str] = Field(None, description="Optional task description")
    priority: int = Field(3, ge=1, le=5, description="Priority from 1 (low) to 5 (high)")
    due_date: Optional[date] = Field(None, description="Due date in ISO format (YYYY-MM-DD), cannot be in the past")
    tags: Optional[list[str]] = Field(None, description="Optional list of tag names")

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
    """Request body for partial task update. Only provided fields are updated."""

    title: Optional[str] = Field(None, min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    priority: Optional[int] = Field(None, ge=1, le=5, description="Priority 1–5")
    due_date: Optional[date] = Field(None, description="Due date (YYYY-MM-DD)")
    tags: Optional[list[str]] = Field(None, description="Tag names (replaces existing tags)")
    completed: Optional[bool] = Field(None, description="Completion status")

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
    """Task as returned by the API."""

    id: int = Field(..., description="Unique task ID")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    priority: int = Field(..., description="Priority 1–5")
    due_date: Optional[date] = Field(None, description="Due date")
    completed: bool = Field(False, description="Whether the task is completed")
    tags: list[str] = Field(default_factory=list, description="Tag names")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    """Paginated list of tasks."""

    total: int = Field(..., description="Total number of tasks matching the filter")
    tasks: list[TaskResponse] = Field(..., description="Tasks in this page")
