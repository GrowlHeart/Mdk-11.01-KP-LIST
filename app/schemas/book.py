from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic_core import PydanticCustomError

from app.time_utils import current_year


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=240)
    author: str = Field(min_length=1, max_length=180)
    genre: str = Field(default="Проза", min_length=1, max_length=80)
    publisher: str = Field(default="", max_length=180)
    year: int = Field(ge=1000)
    description: str = Field(default="", max_length=2000)
    copies: int = Field(default=1, ge=1, le=10000)

    @field_validator("year")
    @classmethod
    def validate_publication_year(cls, value: int) -> int:
        maximum = current_year()
        if value > maximum:
            raise PydanticCustomError(
                "less_than_equal",
                "Год издания должен быть не больше {le}.",
                {"le": maximum},
            )
        return value

    @field_validator("title", "author", "genre", "publisher", "description", mode="before")
    @classmethod
    def strip_text(cls, value):
        return value.strip() if isinstance(value, str) else value


class BookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    genre: str
    publisher: str | None
    year: int
    description: str
    total_copies: int
    available_copies: int
    featured: bool
