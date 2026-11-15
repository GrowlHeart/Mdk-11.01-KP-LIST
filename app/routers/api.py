from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import BookRead, LoanRead, UserRead
from app.services.book_service import BookService
from app.services.loan_service import LoanService


router = APIRouter()


@router.get("/api/books", response_model=list[BookRead], name="api_catalog")
def api_catalog(
    q: str = "",
    genre: str = "",
    session: Session = Depends(get_db),
):
    return BookService(session).catalog(q, genre)


@router.get("/api/books/{book_id}", response_model=BookRead, name="api_book_detail")
def api_book_detail(book_id: int, session: Session = Depends(get_db)):
    book = BookService(session).get(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена.")
    return book


@router.get("/api/me", response_model=UserRead, name="api_me")
def api_me(user: User | None = Depends(get_current_user)):
    if user is None:
        raise HTTPException(status_code=401, detail="Нужно войти в читательский кабинет.")
    return user


@router.get("/api/me/loans", response_model=list[LoanRead], name="api_my_loans")
def api_my_loans(
    user: User | None = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    if user is None:
        raise HTTPException(status_code=401, detail="Нужно войти в читательский кабинет.")
    if user.role != "reader":
        raise HTTPException(status_code=403, detail="Раздел доступен читателям.")
    return LoanService(session).active(user.id)
