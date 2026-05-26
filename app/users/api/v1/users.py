from fastapi import APIRouter, Depends

from app.users.schemas.users import UserCreate
from app.users.service.users import UserService, get_user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/")
def create_user(user_data: UserCreate, user_service: UserService = Depends(get_user_service)):
    """
    Создать нового пользователя с предоставленными данными.\n
    -- Если пользователь с таким именем уже существует, будет выброшено исключение HTTP 400.
    """
    new_user = user_service.create_user(user_data)
    return new_user
