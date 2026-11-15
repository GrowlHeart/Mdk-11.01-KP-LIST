from app.queries import query
from sqlalchemy.orm import Session
from app.models import Book, Favorite


class FavoriteRepository:
    def __init__(self, session: Session):
        self.session = session

    def get(self, user_id: int, book_id: int) -> Favorite | None:
        row = self.session.execute(query("favorites", "get"), {"user_id": user_id, "book_id": book_id}).mappings().first()
        return Favorite(**dict(row)) if row else None

    def books_for_user(self, user_id: int) -> list[tuple[Book, str]]:
        rows = self.session.execute(query("favorites", "books"), {"user_id": user_id}).mappings()
        favorites = []
        for row in rows:
            fields = dict(row)
            note = fields.pop("note")
            favorites.append((Book(**fields), note))
        return favorites

    def add(self, user_id: int, book_id: int) -> None:
        self.session.execute(query("favorites", "add"), {"user_id": user_id, "book_id": book_id})

    def remove(self, favorite: Favorite) -> None:
        self.session.execute(query("favorites", "remove"), {"user_id": favorite.user_id, "book_id": favorite.book_id})

    def update_note(self, user_id: int, book_id: int, note: str) -> None:
        self.session.execute(
            query("favorites", "update_note"),
            {"user_id": user_id, "book_id": book_id, "note": note},
        )

    def remove_for_book(self, book_id: int) -> None:
        self.session.execute(query("favorites", "remove_for_book"), {"book_id": book_id})
