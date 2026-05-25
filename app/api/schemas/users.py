from pydantic import BaseModel, Field, model_validator

CHARACTER_PATTERN = r"^[a-zA-Z0-9_]+$"


class UserBase(BaseModel):
    username: str = Field(..., description="Имя пользователя", max_length=30, pattern=CHARACTER_PATTERN)


class UserCreate(UserBase):
    password: str = Field(..., description="Пароль пользователя", max_length=128)
    password_confirm: str = Field(..., description="Подтверждение пароля", max_length=128)

    @model_validator(mode="before")
    @classmethod
    def passwords_match(cls, values: dict) -> dict:
        if values.get("password") != values.get("password_confirm"):
            raise ValueError("Passwords do not match")
        return values
