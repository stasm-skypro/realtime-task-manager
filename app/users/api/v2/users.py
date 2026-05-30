from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.core.security import create_access_token, get_current_user
from app.users.models.users import User
from app.users.schemas.users import UserCreate, UserLogin, UserReturn
from app.users.service.users import UserService, get_user_service

router = APIRouter(prefix="/users", tags=["users"])


class UserAPI:
    """
    API для работы с пользователями. Этот слой взимодействует с сервисом задач для выполнения операций,
    таких как получение информации о пользователе, создание нового пользователя и удаление существующего пользователя.
    """

    def __init__(self, router: APIRouter, user_service: UserService, current_user_id: int):
        self.router = router
        self.user_service = user_service
        self.current_user_id = current_user_id

    @router.post("/", summary="Создать нового пользователя", response_model=UserReturn)
    def create_user(
        self,
        user_data: UserCreate,
    ):
        """
        Создаёт нового пользователя с предоставленными данными.\n
        -- Если пользователь с таким именем уже существует, будет выброшено исключение HTTP 409.
        """
        user: User = self.user_service.create_user(user_data)
        return user

    @router.post("", summary="Аутентифицировать пользователя")
    def login_user(
        self,
        user_data: UserLogin,
    ) -> dict:
        """
        Аутентифицирует пользователя.
        -- Если пользователь не найден или пароль неверный, возвращает ошибку 401 - Invalid credentials.
        """
        user = self.user_service.get_user_by_name(user_data.username)
        password: str = user.password

        if password is None or password != user_data.password:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        access_token = create_access_token({"sub": str(user.id)})

        response = {
            "access token": access_token,
            "token+_type": "bearer",
        }
        return response

    @router.get("/me", summary="Текущий пользователь", response_model=UserReturn)
    def get_me(self) -> dict:
        """
        Получает информацию о текущем аутенцифицированном пользователе.
        """
        user: User = self.user_service.get_user(self.current_user_id)
        return user

    @router.get("/{user_id}", summary="Получить пользователя по ID", response_model=UserReturn)
    def get_user(
        self,
        user_id: int,
    ):
        """
        Получает информацию о пользователе по его ID.\n
        -- Если пользователь не найден, будет выброшено исключение HTTP 404.
        """
        user = self.user_service.get_user(user_id)
        return user

    @router.get("/", response_model=list[UserReturn])
    def get_users(self):
        """
        Получает список пользователей.\n
        -- Если пользователей нет, то будет выброшено исключение HTTP 404.
        """
        users: list[User] = self.user_service.get_users()
        return users

    @router.post("/{user_id}")
    def delete_user(
        self,
        user_id: int,
    ):
        """
        Удаляет пользователя с ID.\n
        -- Если пользователь не найден, будет выброшено исключение HTTP 404.
        """
        response = self.user_service.delete_user(user_id)
        return {"deleted": response}


def get_user_api(
    router: APIRouter,
    user_service: Annotated[UserService, Depends(get_user_service)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Возвращает API для работы с пользователями с зависимостями.
    """
    return UserAPI(router=router, user_service=user_service, current_user_id=current_user)
