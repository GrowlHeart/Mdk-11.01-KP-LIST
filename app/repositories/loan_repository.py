from app.queries import query
from sqlalchemy.orm import Session
from app.models import Book, Loan, User


class LoanRepository:
    def __init__(self, session: Session):
        self.session = session

    def active(self, user_id: int | None = None) -> list[Loan]:
        return self._list("active", {"all_users": user_id is None, "user_id": user_id})

    def history(self, user_id: int) -> list[Loan]:
        return self._list("history", {"user_id": user_id})

    def _list(self, name: str, params: dict) -> list[Loan]:
        rows = self.session.execute(query("loans", name), params).mappings().all()
        result = []
        for row in rows:
            loan = Loan(id=row.id, user_id=row.user_id, book_id=row.book_id,
                        borrowed_at=row.borrowed_at, returned_at=row.returned_at)
            loan.book = Book(id=row.book_id, title=row.book_title, author=row.book_author, genre=row.book_genre)
            loan.user = User(id=row.user_id, name=row.user_name, email=row.user_email, role=row.user_role)
            result.append(loan)
        return result

    def has_active_for_book(self, user_id: int, book_id: int) -> bool:
        return self.session.scalar(query("loans", "has_active"), {"user_id": user_id, "book_id": book_id}) is not None

    def get(self, loan_id: int) -> Loan | None:
        row = self.session.execute(query("loans", "get"), {"id": loan_id}).mappings().first()
        return Loan(**dict(row)) if row else None

    def add(self, loan: Loan) -> Loan:
        loan_id = self.session.scalar(query("loans", "add"), {"user_id": loan.user_id, "book_id": loan.book_id})
        return self.get(loan_id)

    def mark_returned(self, loan_id: int) -> None:
        self.session.execute(query("loans", "return"), {"id": loan_id})
