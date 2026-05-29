from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.core.security import create_access_token, get_current_user
from app.users.models.users import User
from app.users.schemas.users import UserCreate, UserLogin, UserReturn
from app.users.service.users import UserService, get_user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", summary="Создать нового пользователя", response_model=UserReturn)
def create_user(
    user_data: UserCreate,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    """
    Создаёт нового пользователя с предоставленными данными.\n
    -- Если пользователь с таким именем уже существует, будет выброшено исключение HTTP 409.
    """
    user: User = user_service.create_user(user_data)
    return user


@router.post("", summary="Аутентифицировать пользователя")
def login_user(
    user_data: UserLogin,
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> dict:
    """
    Аутентифицирует пользователя.
    -- Если пользователь не найден или пароль неверный, возвращает ошибку 401 - Invalid credentials.
    """
    user = user_service.get_user_by_name(user_data.username)
    password: str = user.password

    if password is None or password != user_data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token({"sub": user_data.username})

    response = {
        "access token": access_token,
        "token+_type": "bearer",
    }
    return response


@router.get("/me", summary="Текущий пользователь")
def get_me(current_user: Annotated[User, Depends(get_current_user)]) -> dict:
    """
    Получает информации о текущем пользователе.
    """
    return {"current_user": current_user}


@router.get("/{user_id}", summary="Получить пользователя по ID", response_model=UserReturn)
def get_user(
    user_id: int,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    """
    Получает информацию о пользователе по его ID.\n
    -- Если пользователь не найден, будет выброшено исключение HTTP 404.
    """
    user = user_service.get_user(user_id)
    return user


@router.get("/", response_model=list[UserReturn])
def get_users(
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    """
    Получает список пользователей.\n
    -- Если пользователей нет, то будет выброшено исключение HTTP 404.
    """
    users: list[User] = user_service.get_users()
    return users


@router.post("/{user_id}")
def delete_user(
    user_id: int,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    """
    Удаляет пользователя с ID.\n
    -- Если пользователь не найден, будет выброшено исключение HTTP 404.
    """
    response = user_service.delete_user(user_id)
    return {"deleted": response}
