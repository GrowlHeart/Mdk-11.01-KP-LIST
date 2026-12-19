from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import Response

from app.services.report_service import make_report, report_period
from app.services.report_exports import word_report, pdf_report, text_report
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
    start_date: str = "",
    end_date: str = "",
    user: User = Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    report, report_error = None, None
    try:
        first, last = report_period(start_date, end_date)
        start_date, end_date = first.isoformat(), last.isoformat()
        report = make_report(session, first, last)
    except ValueError as error:
        report_error = str(error)
    return templates.TemplateResponse(
        request=request,
        name="librarian.html",
        context={
            "user": user,
            "loans": LoanService(session).active(),
            "notice": request.query_params.get("notice"),
            "report": report, "report_error": report_error,
            "start_date": start_date, "end_date": end_date,
        },
    )


@router.post("/librarian/loans/{loan_id}/return", name="return_book")
def return_book(
    loan_id: int,
    user: User = Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    try:
        LoanService(session).return_book(loan_id)
    except ValueError:
        return RedirectResponse("/librarian?notice=Выдача+уже+закрыта", status_code=303)
    return RedirectResponse("/librarian?notice=Возврат+зарегистрирован", status_code=303)


@router.get("/librarian/reports/export/{file_type}", name="export_loan_report")
def export_loan_report(
    file_type: str,
    start_date: str = "",
    end_date: str = "",
    user: User = Depends(require_roles("admin")),
    session: Session = Depends(get_db),
):
    if file_type not in ("txt", "docx", "pdf"):
        raise HTTPException(404, "Формат отчёта не найден.")
    try:
        first, last = report_period(start_date, end_date)
    except ValueError as error:
        raise HTTPException(400, str(error)) from None
    report = make_report(session, first, last)
    builders = {"txt": text_report, "docx": word_report, "pdf": pdf_report}
    types = {"txt": "text/plain; charset=utf-8", "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "pdf": "application/pdf"}
    content, media_type = builders[file_type](report), types[file_type]
    filename = f"list-loans-{first.isoformat()}-{last.isoformat()}.{file_type}"
    return Response(content, media_type=media_type, headers={
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Cache-Control": "no-store",
    })
