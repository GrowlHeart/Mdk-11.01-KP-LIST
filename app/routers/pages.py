from datetime import timedelta

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.templating import templates
from app.dependencies import get_current_user
from app.models import User
from app.services.book_service import BookService
from app.services.loan_service import LoanService
from app.services.favorite_service import FavoriteService


router = APIRouter()


@router.get("/", response_class=HTMLResponse, name="home")
def home(
    request: Request,
    user: User | None = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"user": user, "books": BookService(session).featured(4)},
    )


@router.get("/profile", response_class=HTMLResponse, name="profile")
def profile(
    request: Request,
    user: User | None = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    if not user:
        return RedirectResponse("/login", status_code=303)
    loans = LoanService(session).active(user.id)
    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "user": user,
            "loans": loans,
            "history": LoanService(session).history(user.id),
            "favorites": FavoriteService(session).books_for_user(user.id),
            "due_dates": {
                loan.id: (loan.borrowed_at + timedelta(days=21)).strftime("%d.%m.%Y")
                for loan in loans
            },
        },
    )
