from sqlalchemy.orm import Session

from app.models import Loan
from app.repositories.book_repository import BookRepository
from app.repositories.loan_repository import LoanRepository


class LoanService:
    def __init__(self, session: Session):
        self.session = session
        self.books = BookRepository(session)
        self.loans = LoanRepository(session)

    def borrow(self, book_id: int, user_id: int) -> None:
        book = self.books.get_for_update(book_id)
        if not book:
            raise ValueError("Книга не найдена.")
        if self.has_active_for_book(user_id, book_id):
            raise ValueError("Эта книга уже у вас. Сначала верните взятый экземпляр.")
        if book.available_copies < 1:
            raise ValueError("Сейчас все экземпляры на руках.")
        self.books.change_available(book_id, -1)
        self.loans.add(Loan(user_id=user_id, book_id=book_id))
        self.session.commit()

    def has_active_for_book(self, user_id: int, book_id: int) -> bool:
        return self.loans.has_active_for_book(user_id, book_id)

    def active(self, user_id: int | None = None) -> list[Loan]:
        return self.loans.active(user_id)

    def return_book(self, loan_id: int) -> None:
        loan = self.loans.get(loan_id)
        if not loan or loan.returned_at is not None:
            raise ValueError("Активная выдача не найдена.")
        book = self.books.get_for_update(loan.book_id)
        # Re-read after waiting for the book lock: another request may have
        # returned this loan while this request was waiting.
        loan = self.loans.get(loan_id)
        if not loan or loan.returned_at is not None:
            raise ValueError("Активная выдача не найдена.")
        self.loans.mark_returned(loan_id)
        if book.available_copies < book.total_copies:
            self.books.change_available(book.id, 1)
        self.session.commit()
