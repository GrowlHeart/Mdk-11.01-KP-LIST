from datetime import datetime, timedelta, timezone


def current_year() -> int:
    """Current calendar year in Kostroma (UTC+3)."""
    return datetime.now(timezone(timedelta(hours=3))).year


def utc_now() -> datetime:
    """SQL Server DateTime stores UTC dates without a timezone offset."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
