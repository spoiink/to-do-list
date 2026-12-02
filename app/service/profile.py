from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models import User
from app.schemas import ProfileUpdate, TokenPair, PasswordChange
from app.repository import users as users_repository
from app.repository import ref_token as ref_token_repos
from app.clients import media as media_client
from app.service.ref_token import issue_token_pair
from app.utils.security import verify_password, hash_password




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



def change_password(db: Session, user: User, data: PasswordChange) -> TokenPair:
    # verify_password ничего не бросает — она возвращает True/False, поэтому if, а не try
    if not verify_password(
        data.old_pwd, 
        user.hashed_password,
        ):
        raise HTTPException(
            status_code=400,                       # не 401: токен валиден, неверен только пароль
            detail="Old password is incorrect"
        )

    # Старый пароль уже проверен выше, поэтому достаточно сравнить строки из запроса
    if data.new_pwd == data.old_pwd:
        raise HTTPException(
            status_code=400,
            detail="New password can not match old one"
        )

    # В БД кладём только хеш, сам пароль нигде не храним
    users_repository.update_user(db, user, {"hashed_password": hash_password(data.new_pwd)})

    # Разлогиниваем все сессии (в т.ч. чужие, если пароль украли)...
    ref_token_repos.revoke_all_for_user(db, user.id)
    # ...и только ПОСЛЕ этого выдаём новую пару, иначе revoke_all отзовёт и её
    return issue_token_pair(db, user)

    
