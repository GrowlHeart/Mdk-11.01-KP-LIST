from datetime import datetime, timedelta, timezone


def current_year() -> int:
    return datetime.now(timezone(timedelta(hours=3))).year


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)
