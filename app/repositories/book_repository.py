from app.queries import query
from sqlalchemy.orm import Session
from app.models import Book


class BookRepository:
    def __init__(self, session: Session):
        self.session = session

    def _books(self, sql, params=None):
        return [Book(**dict(row)) for row in self.session.execute(query("books", sql), params or {}).mappings()]

    def search(self, query: str = "", genre: str = "", sort: str = "title", available: bool = False) -> list[Book]:
        pattern = query.strip()
        for char in ("/", "%", "_", "["):
            pattern = pattern.replace(char, "/" + char)
        return self._books("search", {"has_query": bool(query), "pattern": f"%{pattern}%", "has_genre": bool(genre), "genre": genre, "sort": sort, "available": available})

    def featured(self, limit: int = 5) -> list[Book]:
        return self._books("featured", {"limit": limit})

    def get(self, book_id: int) -> Book | None:
        books = self._books("get", {"id": book_id})
        return books[0] if books else None

    def increment_views(self, book_id: int) -> None:
        self.session.execute(query("books", "increment_views"), {"id": book_id})

    def get_for_update(self, book_id: int) -> Book | None:
        books = self._books("get_for_update", {"id": book_id})
        return books[0] if books else None

    def genres(self) -> list[str]:
        return list(self.session.scalars(query("books", "genres")))

    def add(self, book: Book) -> Book:
        params = {name: getattr(book, name) for name in ("title", "author", "genre", "publisher", "year", "description", "total_copies", "available_copies")}
        params["featured"] = bool(book.featured)
        return self.get(self.session.scalar(query("books", "add"), params))

    def change_available(self, book_id: int, amount: int) -> None:
        self.session.execute(query("books", "change_available"), {"amount": amount, "id": book_id})

    def update(self, book: Book) -> None:
        fields = ("id", "title", "author", "genre", "publisher", "year", "description", "total_copies", "available_copies")
        self.session.execute(query("books", "update"), {name: getattr(book, name) for name in fields})

    def has_loan_history(self, book_id: int) -> bool:
        return self.session.scalar(query("books", "has_loan_history"), {"id": book_id}) is not None

    def remove(self, book_id: int) -> None:
        self.session.execute(query("books", "remove"), {"id": book_id})
