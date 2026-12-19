from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy.orm import Session

from app.queries import query

MOSCOW = timezone(timedelta(hours=3))


def report_period(start: str = "", end: str = "") -> tuple[date, date]:
    today = datetime.now(MOSCOW).date()
    try:
        first = date.fromisoformat(start) if start else today.replace(day=1)
        last = date.fromisoformat(end) if end else today
    except ValueError:
        raise ValueError("Укажите корректные даты начала и окончания периода.") from None
    if not (1900 <= first.year <= 9998 and 1900 <= last.year <= 9998):
        raise ValueError("Укажите даты с 1900 по 9998 год.")
    if first > last:
        raise ValueError("Дата начала не может быть позже даты окончания.")
    return first, last


@dataclass
class LoanReport:
    start: date
    end: date
    rows: list[dict]
    generated_at: datetime

    @property
    def returned(self) -> int:
        return sum(row["returned_at"] is not None for row in self.rows)

    @property
    def active(self) -> int:
        return len(self.rows) - self.returned


def make_report(session: Session, start: date, end: date) -> LoanReport:
    since = datetime.combine(start, time.min, MOSCOW).astimezone(timezone.utc).replace(tzinfo=None)
    until = datetime.combine(end + timedelta(days=1), time.min, MOSCOW).astimezone(timezone.utc).replace(tzinfo=None)
    rows = [dict(row) for row in session.execute(query("loans", "report"), {"since": since, "until": until}).mappings()]
    for row in rows:
        for field in ("borrowed_at", "returned_at"):
            if row[field] is not None:
                row[field] = row[field].replace(tzinfo=timezone.utc).astimezone(MOSCOW)
    return LoanReport(start, end, rows, datetime.now(MOSCOW))
