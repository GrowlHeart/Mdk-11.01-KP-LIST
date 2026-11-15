from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, EmailStr, Field, field_validator



LibraryEmail = Annotated[
    EmailStr | Literal['admin@list.local', 'reader@list.local', 'librarian@list.local'],
    BeforeValidator(lambda value: value.strip().lower() if isinstance(value, str) else value),
]


class LoginInput(BaseModel):
    email: LibraryEmail
    password: str = Field(min_length=1, max_length=128)
    portal: Literal['reader', 'staff'] = 'reader'


class ReaderCreate(LoginInput):
    name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name", mode="before")
    @classmethod
    def clean_name(cls, value):
        return value.strip() if isinstance(value, str) else value

    @field_validator("password")
    @classmethod
    def reject_blank_password(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Пароль не может состоять только из пробелов.")
        return value


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: LibraryEmail
    role: str
