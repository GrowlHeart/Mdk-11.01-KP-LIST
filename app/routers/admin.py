from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import get_db
from app.templating import templates
from app.dependencies import require_roles
from app.models import User
from app.routers.form_errors import field_errors
from app.schemas.book import BookCreate
from app.services.book_service import BookService
from app.time_utils import current_year


router = APIRouter()


def admin_response(
    request: Request, user: User, session: Session,
    *, book_id=None, values=None, errors=None, error=None, status_code=200,
):
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={
            "user": user, "books": BookService(session).catalog(),
            "values": values or {}, "errors": errors or {}, "error": error,
            "current_year": current_year(), "book_id": book_id,
        },
        status_code=status_code,
    )


@router.get("/admin", response_class=HTMLResponse, name="admin")
def admin_page(
    request: Request,
    user: User = Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    return admin_response(request, user, session)


@router.get("/admin/books/{book_id}/edit", response_class=HTMLResponse)
def admin_edit_book(
    book_id: int,
    request: Request,
    user: User = Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    book = BookService(session).get(book_id)
    if book is None:
        return admin_redirect("Книга не найдена.", error=True)
    values = {field: getattr(book, field) for field in ("title", "author", "genre", "year", "description")}
    values.update(publisher=book.publisher or "", copies=book.total_copies)
    return admin_response(request, user, session, book_id=book_id, values=values)


@router.post("/admin/books", name="admin_add_book")
def admin_save_book(
    request: Request,
    book_id: int | None = Form(None),
    title: str = Form(''),
    author: str = Form(''),
    genre: str = Form(''),
    publisher: str = Form(''),
    year: str = Form(''),
    copies: str = Form(''),
    description: str = Form(""),
    user: User = Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    values = dict(
        title=title, author=author, genre=genre,
        year=year, copies=copies, publisher=publisher, description=description,
    )
    try:
        book_data = BookCreate(**values)
        BookService(session).save_book(book_data, book_id)
    except ValidationError as error:
        return admin_response(
            request, user, session, book_id=book_id, values=values, errors=field_errors(error),
            error="Проверьте отмеченные поля книги.", status_code=400,
        )
    except LookupError as error:
        return admin_redirect(str(error), error=True)
    except ValueError as error:
        session.rollback()
        return admin_response(
            request, user, session, book_id=book_id, values=values,
            errors={"copies": str(error)}, error="Проверьте количество экземпляров.", status_code=400,
        )
    return admin_redirect("Книга добавлена." if book_id is None else "Изменения сохранены.")


@router.post("/admin/books/{book_id}/delete")
def admin_delete_book(
    book_id: int,
    user: User = Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    try:
        BookService(session).delete_book(book_id)
    except (LookupError, ValueError) as error:
        return admin_redirect(str(error), error=True)
    return admin_redirect("Книга удалена.")


def admin_redirect(message: str, *, error: bool = False) -> RedirectResponse:
    params = urlencode({"error" if error else "notice": message})
    return RedirectResponse(f"/admin?{params}", status_code=303)
