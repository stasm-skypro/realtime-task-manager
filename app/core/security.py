"""
Модуль для создания и проверки токенов доступа, и получения информации о пользователе по токену.
"""

from datetime import UTC, datetime, timedelta

import jwt
from fastapi.security import HTTPBearer

from app.core.config import ALGORITHM, SECRET_KEY
from app.users.exceptions.user import SecretVariablesFailedException

security = HTTPBearer()


def create_access_token(data: dict) -> str:
    payload: dict = data.copy()
    payload["exp"] = datetime.now(tz=UTC) + timedelta(minutes=30)

    if SECRET_KEY is None or ALGORITHM is None:
        raise SecretVariablesFailedException("Sercret variables must set in env file")

    return jwt.encode(payload=payload, key=SECRET_KEY, algorithm=ALGORITHM)
