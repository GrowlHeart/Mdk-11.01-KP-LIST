from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginInput, ReaderCreate
from app.security import hash_password, verify_password


class AuthService:
    def __init__(self, session: Session):
        self.session = session
        self.users = UserRepository(session)

    def authenticate(self, data: LoginInput) -> User | None:
        user = self.users.get_by_email(data.email)
        if user and verify_password(data.password, user.password_hash):
            if (user.role == "reader") == (data.portal == "reader"):
                return user
        return None

    def register(self, data: ReaderCreate) -> User:
        if self.users.get_by_email(data.email):
            raise ValueError("Пользователь с такой почтой уже зарегистрирован.")
        try:
            user = self.users.add(User(
                name=data.name,
                email=data.email,
                password_hash=hash_password(data.password),
                role="reader",
            ))
            self.session.commit()
        except IntegrityError:
            # A second request can register this address after the first check.
            self.session.rollback()
            if self.users.get_by_email(data.email):
                raise ValueError("Пользователь с такой почтой уже зарегистрирован.") from None
            raise
        return user
