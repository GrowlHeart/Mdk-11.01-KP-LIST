from app.queries import query
from sqlalchemy.orm import Session
from app.models import User


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def _get(self, sql, params):
        row = self.session.execute(query("users", sql), params).mappings().first()
        return User(**dict(row)) if row else None

    def get_by_email(self, email: str) -> User | None:
        return self._get("by_email", {"email": email})

    def get(self, user_id: int) -> User | None:
        return self._get("get", {"id": user_id})

    def add(self, user: User) -> User:
        params = {name: getattr(user, name) for name in ("name", "email", "password_hash", "role")}
        return self.get(self.session.scalar(query("users", "add"), params))
