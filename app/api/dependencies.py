from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db_session
from app.core.services import TaskService


def get_db():
    yield from get_db_session()


def get_task_service(db: Session = Depends(get_db)) -> TaskService:
    return TaskService(db)
