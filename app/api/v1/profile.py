from typing import Annotated

from sqlalchemy.orm import Session
from fastapi import (
    APIRouter, Body, Depends, 
    HTTPException, status,
    UploadFile
)


from app.repository.profile import get_current_user
from app.schemas import (
    ProfileUpdate, UserProfile, PasswordChange, TokenPair,
    PROFILE_UPDATE_EXAMPLES,
)
from app.models import User
from app.dependency import get_db
from app.service import profile as profile_service


router = APIRouter()


@router.get("/profile/me", response_model=UserProfile)   # Читаем профиль
def read_profile(current_user: User = Depends(get_current_user)):
    return current_user     

@router.patch("/profile/me", response_model=UserProfile)   # Меняем отдельные поля профиля
def update_profile(
    data: Annotated[ProfileUpdate, Body(openapi_examples=PROFILE_UPDATE_EXAMPLES)],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return profile_service.update_profile(db, current_user, data)


@router.put("/profile/avatar", response_model=UserProfile)  # Загружаем или заменяем аватар. Принимай UploadFile
def upload_avatar(
    file: UploadFile,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return profile_service.set_avatar(db, current_user, file)

@router.delete("/profile/avatar", response_model=UserProfile)  # Удаляем аватар
def remove_avatar(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return profile_service.remove_avatar(db, current_user)
    

@router.patch("/profile/password", response_model=TokenPair)   # Меняем пароль, выдаём новую пару токенов
def change_password(
    data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return profile_service.change_password(db, current_user, data)
