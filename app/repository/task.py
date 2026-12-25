from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.enum import TaskStatus
from app.models import Task, User
from app.schemas import TaskCreate, TaskUpdate


def get_task(db: Session, task_id: int, user_id: int) -> Task | None:
    return db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()


def get_tasks(
        db: Session, 
        user_id: int,
        status: TaskStatus | None,
        date_from: date | None,
        date_to: date | None,
        limit: int | None,
        after_id: int | None
    ) -> list[Task]:

    # collect response object
    query = db.query(Task).filter(Task.user_id == user_id)

    if status is not None:
        query = query.filter(Task.status == status)
    if date_from is not None:
        query = query.filter(Task.created_at >= date_from)
    if date_to is not None:
        query = query.filter(Task.created_at < date_to + timedelta(days=1))
    if after_id is not None: 
        query = query.filter(Task.id < after_id)

    return query.order_by(Task.id.desc()).limit(limit).all()


def create_task(
    db: Session,
    user_id: int,
    data: TaskCreate,
) -> Task:
    task = Task(
        user_id=user_id,
        title=data.title,
        description=data.description,
        category=data.category,
    )
    db.add(task)
    db.flush()
    return task


def update_task(db: Session, task: Task, fields: dict) -> Task:
    for field, value in fields.items():
        setattr(task, field, value)
    db.flush()
    return task



def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.flush()



    
