from fastapi import APIRouter

from app.users.schemas.users import UserCreate
from app.users.service.users import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/")
def create_user(user_data: UserCreate, user_service: UserService):
    """
    Создать нового пользователя с предоставленными данными.
    -- Если пользователь с таким именем уже существует, будет выброшено исключение HTTP 400.
    """
    new_user = user_service.create_user(user_data)
    return new_user
