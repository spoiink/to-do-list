from sqlalchemy.orm import Session

from app.models import User, Task
from app.schemas import TaskCreate
from app.repository import task as task_repos

def create_task(
    db: Session,
    user: User,
    data: TaskCreate,
    )-> Task:
    task = task_repos.create_task(db, user.id, data)
    db.commit()
    db.refresh(task)
    return task

