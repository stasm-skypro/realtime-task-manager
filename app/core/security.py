"""
Модуль для создания и проверки токенов доступа, и получения информации о пользователе по токену.
"""

from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import ALGORITHM, SECRET_KEY
from app.users.exceptions.user import SecretVariablesFailedException

security = HTTPBearer()


def create_access_token(data: dict) -> str:
    """
    Создает токен доступа на основе переданных данных.
    """
    payload: dict = data.copy()
    payload["exp"] = datetime.now(tz=UTC) + timedelta(minutes=30)

    if SECRET_KEY is None or ALGORITHM is None:
        raise SecretVariablesFailedException("Sercret variables must be set in environment variables")

    return jwt.encode(payload=payload, key=SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)]) -> int:
    """
    Получает текущего пользователя из токена доступа
    """
    token: str = credentials.credentials

    if SECRET_KEY is None or ALGORITHM is None:
        raise SecretVariablesFailedException("Sercret variables must be set in environment variables")

    try:
        payload: dict = jwt.decode(jwt=token, key=SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = int(payload["sub"])
        return user_id

    except jwt.InvalidTokenError as e:
        raise HTTPException(status_code=401, detail="Invalid token") from e
