from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.templating import templates
from app.dependencies import get_current_user, require_roles
from app.models import User
from app.services.book_service import BookService
from app.services.loan_service import LoanService
from app.services.favorite_service import FavoriteService


router = APIRouter()


@router.get("/catalog", response_class=HTMLResponse, name="catalog")
def catalog(
    request: Request,
    q: str = "",
    genre: str = "",
    sort: str = "title",
    available: bool = False,
    user: User | None = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    sort = sort if sort in ("title", "popular", "newest", "author") else "title"
    books = BookService(session)
    return templates.TemplateResponse(
        request=request,
        name="catalog.html",
        context={
            "user": user,
            "books": books.catalog(q, genre, sort, available),
            "genres": books.genres(),
            "q": q,
            "selected_genre": genre,
            "selected_sort": sort,
            "available_only": available,
        },
    )


@router.get("/books/{book_id}", response_class=HTMLResponse, name="book_detail")
def book_detail(
    book_id: int,
    request: Request,
    user: User | None = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    books = BookService(session)
    book = books.get(book_id)
    if not book:
        return RedirectResponse("/catalog", status_code=303)
    viewed_books = request.session.get("viewed_books", [])
    if book_id not in viewed_books:
        books.record_view(book_id)
        # Bound the signed session cookie while preventing reload inflation.
        request.session["viewed_books"] = (viewed_books + [book_id])[-128:]
    return templates.TemplateResponse(
        request=request,
        name="book.html",
        context={
            "user": user,
            "book": book,
            "already_borrowed": bool(
                user and user.role == "reader"
                and LoanService(session).has_active_for_book(user.id, book_id)
            ),
            "is_favorite": bool(
                user and user.role == "reader"
                and FavoriteService(session).is_saved(user.id, book_id)
            ),
        },
    )


@router.post("/books/{book_id}/borrow", name="borrow_book")
def borrow_book(
    book_id: int,
    user: User = Depends(require_roles("reader")),
    session: Session = Depends(get_db),
):
    try:
        LoanService(session).borrow(book_id, user.id)
        return RedirectResponse("/profile?notice=Книга+добавлена+в+ваши+выдачи", status_code=303)
    except ValueError as error:
        return RedirectResponse(f"/books/{book_id}?error={error}", status_code=303)


@router.post("/books/{book_id}/favorite", name="favorite_book")
def favorite_book(
    book_id: int,
    saved: bool = Form(True),
    from_profile: bool = Form(False),
    user: User = Depends(require_roles("reader")),
    session: Session = Depends(get_db),
):
    try:
        FavoriteService(session).set_saved(user.id, book_id, saved)
    except ValueError:
        return RedirectResponse("/catalog", status_code=303)
    target = "/profile" if from_profile else f"/books/{book_id}"
    return RedirectResponse(target, status_code=303)

@router.post("/books/{book_id}/favorite/note", name="favorite_note")
def favorite_note(
    book_id: int,
    note: str = Form(""),
    user: User = Depends(require_roles("reader")),
    session: Session = Depends(get_db),
):
    try:
        FavoriteService(session).save_note(user.id, book_id, note)
    except ValueError as error:
        return RedirectResponse("/profile?" + urlencode({"error": str(error)}), status_code=303)
    return RedirectResponse("/profile?notice=Заметка+сохранена#favorites-title", status_code=303)
