from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.enum import TaskStatus
from app.repository.profile import get_current_user
from app.dependency import get_db
from app.models import User
from app.schemas import TaskCreate, TaskResponse, TaskUpdate
from app.service import task as task_service


router = APIRouter()

@router.post("/task", response_model=TaskResponse, status_code=201)
def create_task(
        data: TaskCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
        ):
    return task_service.create_task(db, current_user, data)


@router.get("/tasks", response_model=list[TaskResponse])  # limit и offset в GET. Без них со временем список задач будет приходить целиком
def get_task_list(
        status: TaskStatus | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        limit: int = Query(default=10, ge=1, le=50),
        after_id: int | None = Query(default=None, ge=1),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ):
    return task_service.get_tasks_list(
        db, 
        current_user, 
        status, 
        date_from, 
        date_to,
        limit,
        after_id
    )


@router.get("/task/{task_id}", response_model=TaskResponse) 
def get_task(
        task_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ):
    return task_service.read_task(
        db,
        current_user, 
        task_id,
    )


@router.patch("/task/{task_id}", response_model=TaskResponse)
def update_task(
        task_id: int,
        data: TaskUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
        ):
    return task_service.update_task(
        db, 
        current_user, 
        task_id, 
        data
        )



@router.delete("/task/{task_id}", status_code=204)
def delete_task(
        task_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ):
    return task_service.remove_task(db, current_user, task_id)