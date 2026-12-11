from sqlalchemy.orm import Session

from app.models import Task
from app.schemas import TaskCreate


def get_task(db: Session, task_id: int, user_id: int) -> Task | None:
    return db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).scalar()


def get_tasks(db: Session, user_id: int) -> list[Task]:
    return (
        db.query(Task)
        .filter(Task.user_id == user_id)
        .order_by(Task.created_at.desc())
        .all()
    )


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
