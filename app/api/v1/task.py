from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.repository.profile import get_current_user
from app.repository import task as task_repository
from app.dependency import get_db
from app.models import Task, User
from app.schemas import TaskCreate, TaskResponse
from app.service import task as task_service
router = APIRouter()

@router.post("/task", response_model=TaskResponse, status_code=201)
def create_task(data: TaskCreate,
                db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user),
                ):
    return task_service.create_task(db, current_user, data)
