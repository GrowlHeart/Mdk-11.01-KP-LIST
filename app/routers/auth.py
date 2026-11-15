from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import get_db
from app.templating import templates
from app.dependencies import get_current_user
from app.models import User
from app.routers.form_errors import field_errors
from app.schemas.auth import LoginInput, ReaderCreate
from app.services.auth_service import AuthService


router = APIRouter()


def auth_response(request, mode, *, values=None, errors=None, error=None, status_code=200):
    return templates.TemplateResponse(
        request=request,
        name='login.html',
        context={
            'user': None, 'mode': mode, 'values': values or {},
            'errors': errors or {}, 'error': error,
        },
        status_code=status_code,
    )


@router.get("/login", response_class=HTMLResponse, name="login")
def login_page(
    request: Request, user: User | None = Depends(get_current_user)
):
    if user:
        return RedirectResponse("/", status_code=303)
    return auth_response(request, 'login', error=request.query_params.get('error'))


@router.post("/login", name="login_submit")
def login_submit(
    request: Request,
    email: str = Form(''),
    password: str = Form(''),
    portal: str = Form('reader'),
    session: Session = Depends(get_db),
):
    values = {'email': email, 'portal': portal if portal in ('reader', 'staff') else 'reader'}
    try:
        login_data = LoginInput(email=email, password=password, portal=portal)
    except ValidationError as error:
        return auth_response(
            request, 'login', values=values, errors=field_errors(error),
            error='Проверьте отмеченные поля.', status_code=400,
        )
    user = AuthService(session).authenticate(login_data)
    if not user:
        return auth_response(
            request, 'login', values=values,
            error='Не удалось войти. Проверьте почту, пароль и выбранный раздел.', status_code=400,
        )
    request.session.clear()
    request.session["user_id"] = user.id
    target = '/admin' if user.role == 'admin' else '/librarian' if user.role == 'librarian' else '/profile'
    return RedirectResponse(target, status_code=303)


@router.get("/register", response_class=HTMLResponse, name="register")
def register_page(
    request: Request, user: User | None = Depends(get_current_user)
):
    if user:
        return RedirectResponse("/", status_code=303)
    return auth_response(request, 'register', error=request.query_params.get('error'))


@router.post("/register", name="register_submit")
def register_submit(
    request: Request,
    name: str = Form(''),
    email: str = Form(''),
    password: str = Form(''),
    session: Session = Depends(get_db),
):
    try:
        reader_data = ReaderCreate(name=name, email=email, password=password)
        user = AuthService(session).register(reader_data)
    except ValidationError as error:
        return auth_response(
            request, 'register', values={'name': name, 'email': email},
            errors=field_errors(error), error='Проверьте отмеченные поля.', status_code=400,
        )
    except ValueError as error:
        return auth_response(
            request, 'register', values={'name': name, 'email': email},
            errors={'email': str(error)}, error=str(error), status_code=400,
        )
    request.session.clear()
    request.session["user_id"] = user.id
    return RedirectResponse("/", status_code=303)


@router.post("/logout", name="logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)
