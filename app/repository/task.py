from sqlalchemy.orm import Session

from app.models import Task


def get_task(db: Session, task_id: int, user_id: int) -> Task | None:
    return db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).scalar()


def get_tasks(db: Session, task_id: int, user_id: int) -> Task | None:
    return (
        db.query(Task)
        .filter(Task.user_id == user_id)
        .all()
        .order_by(Task.created_at.desc())
    )


def create_task(
    db: Session,
    login: str,
    username: str,
    hashed_password: str,
) -> Task:
    task = Task(
        title=title,
        description=description,
        status=status,
        created_at=created_at,
        category=category,
    )
    db.add(task)
    db.flush()
    return task
