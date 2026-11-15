from sqlalchemy.orm import Session

from app.models import Book
from app.repositories.book_repository import BookRepository
from app.repositories.favorite_repository import FavoriteRepository


class FavoriteService:
    def __init__(self, session: Session):
        self.session = session
        self.books = BookRepository(session)
        self.favorites = FavoriteRepository(session)

    def books_for_user(self, user_id: int) -> list[tuple[Book, str]]:
        return self.favorites.books_for_user(user_id)

    def is_saved(self, user_id: int, book_id: int) -> bool:
        return self.favorites.get(user_id, book_id) is not None

    def set_saved(self, user_id: int, book_id: int, saved: bool) -> None:
        if self.books.get_for_update(book_id) is None:
            raise ValueError("Книга не найдена.")
        favorite = self.favorites.get(user_id, book_id)
        if saved and favorite is None:
            self.favorites.add(user_id, book_id)
        elif not saved and favorite is not None:
            self.favorites.remove(favorite)
        self.session.commit()

    def save_note(self, user_id: int, book_id: int, note: str) -> None:
        if len(note) > 300:
            raise ValueError("Заметка должна быть не длиннее 300 символов.")
        if self.books.get_for_update(book_id) is None or self.favorites.get(user_id, book_id) is None:
            raise ValueError("Сначала добавьте книгу в избранное.")
        self.favorites.update_note(user_id, book_id, note.strip())
        self.session.commit()
