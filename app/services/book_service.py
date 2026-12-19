from sqlalchemy.orm import Session

from app.models import Author, Book, Genre, Publisher
from app.repositories.book_repository import BookRepository
from app.repositories.favorite_repository import FavoriteRepository
from app.repositories.reference_repository import ReferenceRepository
from app.schemas.book import BookCreate


class BookService:
    def __init__(self, session: Session):
        self.session = session
        self.books = BookRepository(session)
        self.references = ReferenceRepository(session)

    def catalog(self, query: str = "", genre: str = "", sort: str = "title", available: bool = False) -> list[Book]:
        return self.books.search(query=query, genre=genre, sort=sort, available=available)

    def featured(self, limit: int = 5) -> list[Book]:
        return self.books.featured(limit)

    def get(self, book_id: int) -> Book | None:
        return self.books.get(book_id)

    def record_view(self, book_id: int) -> None:
        self.books.increment_views(book_id)
        self.session.commit()

    def genres(self) -> list[str]:
        return self.books.genres()

    def save_book(self, data: BookCreate, book_id: int | None = None) -> Book:
        if book_id is None:
            book = Book()
            borrowed = 0
        else:
            book = self.books.get_for_update(book_id)
            if book is None:
                raise LookupError("Книга не найдена.")
            borrowed = book.total_copies - book.available_copies
            if data.copies < borrowed:
                raise ValueError(f"На руках {borrowed} экз. Укажите не меньше этого числа.")

        self.references.ensure(Author, data.author)
        self.references.ensure(Genre, data.genre)
        if data.publisher:
            self.references.ensure(Publisher, data.publisher)

        for field in ("title", "author", "genre", "year", "description"):
            setattr(book, field, getattr(data, field))
        book.publisher = data.publisher or None
        book.total_copies = data.copies
        book.available_copies = data.copies - borrowed
        if book_id is None:
            book = self.books.add(book)
        else:
            self.books.update(book)
        self.session.commit()
        return book

    def delete_book(self, book_id: int) -> None:
        if self.books.get_for_update(book_id) is None:
            raise LookupError("Книга не найдена.")
        if self.books.has_loan_history(book_id):
            raise ValueError("У книги есть история выдач. Её нельзя удалить.")
        FavoriteRepository(self.session).remove_for_book(book_id)
        self.books.remove(book_id)
        self.session.commit()
