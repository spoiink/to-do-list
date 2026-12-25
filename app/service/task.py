from datetime import date

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.enum import TaskStatus
from app.models import User, Task
from app.schemas import TaskCreate, TaskUpdate
from app.repository import task as task_repos




def _get_task_or_404(
    db: Session, 
    task_id: int, 
    user_id: int
) -> Task:
    task = task_repos.get_task(db, task_id, user_id)
    if task is None:
        raise HTTPException(404, "Задача не найдена")
    return task



def create_task(
    db: Session,
    user: User,
    data: TaskCreate,
) -> Task:
    task = task_repos.create_task(db, user.id, data)
    db.commit()    # Коммит в сервисе удобнее, когда одна операция трогает несколько таблиц.
    db.refresh(task)
    return task


def read_task(
    db: Session,
    current_user: User,
    task_id: int,
) -> Task:

    task = _get_task_or_404(db, task_id, current_user.id)
                      
    return task



def get_tasks_list(
    db: Session,
    current_user: User,
    status: TaskStatus | None,
    date_from: date | None,
    date_to: date | None,
    limit: int | None,
    after_id: int | None
) -> list[Task]:
    return task_repos.get_tasks(
        db, 
        current_user.id, 
        status,
        date_from, 
        date_to,
        limit=limit,
        after_id=after_id
    )


def update_task(
    db: Session, 
    current_user: User, 
    task_id: int, 
    data: TaskUpdate
) -> Task:
    
    task = _get_task_or_404(db, task_id, current_user.id)

    fields = data.model_dump(exclude_unset=True)

    task_repos.update_task(db, task, fields)
    db.commit()
    db.refresh(task)
    return task



def remove_task(
        db: Session,
        current_user: User,
        task_id: int, 
    ) -> None:

    task = _get_task_or_404(db, task_id=task_id, user_id=current_user.id)

    task_repos.delete_task(db, task)
    db.commit()

