from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models import User
from app.schemas import ProfileUpdate
from app.repository import users as users_repository
from app.clients import media as media_client




def update_profile(db: Session, user: User, data: ProfileUpdate) -> User:
    fields = data.model_dump(exclude_unset=True)

    new_username = fields.get("username")
    if new_username is not None:
        if new_username == user.username:
            raise HTTPException(400, "Новый username совпадает с текущим")
        if users_repository.get_user(db, "username", new_username):
            raise HTTPException(409, "Этот username уже занят")

    return users_repository.update_user(db, user, fields)



def set_avatar(db: Session, user: User, file: UploadFile) -> User:
    old_url = user.avatar_url
    new_url = media_client.upload_image(file)
    try:
        user = users_repository.update_user(db, user, {"avatar_url": new_url})
    except Exception:
        media_client.delete_image(new_url)
        raise

    if old_url:
        media_client.delete_image(old_url)
    return user


def remove_avatar(db: Session, user: User) -> User:
    old_url = user.avatar_url
    if old_url is None:
        return user                                  # нечего удалять — не ошибка
    user = users_repository.update_user(db, user, {"avatar_url": None})
    media_client.delete_image(old_url)
    return user