from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LoanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    book_id: int
    borrowed_at: datetime
    returned_at: datetime | None
