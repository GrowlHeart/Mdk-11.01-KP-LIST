from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.templating import templates
from app.dependencies import require_roles
from app.models import User
from app.services.loan_service import LoanService


router = APIRouter()


@router.get("/librarian", response_class=HTMLResponse, name="librarian")
def librarian_page(
    request: Request,
    user: User = Depends(require_roles("admin", "librarian")),
    session: Session = Depends(get_db),
):
    return templates.TemplateResponse(
        request=request,
        name="librarian.html",
        context={
            "user": user,
            "loans": LoanService(session).active(),
            "notice": request.query_params.get("notice"),
        },
    )


@router.post("/librarian/loans/{loan_id}/return", name="return_book")
def return_book(
    loan_id: int,
    user: User = Depends(require_roles("admin", "librarian")),
    session: Session = Depends(get_db),
):
    try:
        LoanService(session).return_book(loan_id)
    except ValueError:
        return RedirectResponse("/librarian?notice=Выдача+уже+закрыта", status_code=303)
    return RedirectResponse("/librarian?notice=Возврат+зарегистрирован", status_code=303)
