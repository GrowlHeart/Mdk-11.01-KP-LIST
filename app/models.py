from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Unicode
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from app.time_utils import utc_now


class Base(DeclarativeBase):
    pass


class Role(Base):
    __tablename__ = "roles"

    code: Mapped[str] = mapped_column(Unicode(20), primary_key=True)
    title: Mapped[str] = mapped_column(Unicode(80))


class Author(Base):
    __tablename__ = "authors"

    name: Mapped[str] = mapped_column(Unicode(180), primary_key=True)


class Genre(Base):
    __tablename__ = "genres"

    name: Mapped[str] = mapped_column(Unicode(80), primary_key=True)


class Publisher(Base):
    __tablename__ = "publishers"

    name: Mapped[str] = mapped_column(Unicode(180), primary_key=True)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Unicode(120))
    email: Mapped[str] = mapped_column(Unicode(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(Unicode(255))
    role: Mapped[str] = mapped_column(ForeignKey("roles.code", name="fk_users_role"), default="reader")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    loans: Mapped[list["Loan"]] = relationship(back_populates="user")


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(Unicode(240), index=True)
    author: Mapped[str] = mapped_column(ForeignKey("authors.name", name="fk_books_author"), index=True)
    genre: Mapped[str] = mapped_column(ForeignKey("genres.name", name="fk_books_genre"), default="Проза")
    publisher: Mapped[str | None] = mapped_column(ForeignKey("publishers.name", name="fk_books_publisher"))
    year: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(Unicode(2000), default="")
    total_copies: Mapped[int] = mapped_column(Integer, default=1)
    available_copies: Mapped[int] = mapped_column(Integer, default=1)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    featured: Mapped[bool] = mapped_column(Boolean, default=False)
    loans: Mapped[list["Loan"]] = relationship(back_populates="book")


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), index=True)
    borrowed_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    returned_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    user: Mapped[User] = relationship(back_populates="loans")
    book: Mapped[Book] = relationship(back_populates="loans")


class Favorite(Base):
    __tablename__ = "favorites"

    note: Mapped[str] = mapped_column(Unicode(300), default="")

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
