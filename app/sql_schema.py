import re
from pathlib import Path

from sqlalchemy import create_engine

from app.config import settings


def apply_schema() -> None:
    """Execute the project's T-SQL script on SQL Server, batch by batch."""
    path = Path(__file__).resolve().parent.parent / "sql" / "001_schema.sql"
    script = path.read_text(encoding="utf-8")
    # Settings only permits letters, digits and underscores in database names.
    name = settings.database_name
    script = script.replace("[library]", f"[{name}]").replace("N'library'", f"N'{name}'")
    server = create_engine(
        settings.database_url.set(database="master"),
        isolation_level="AUTOCOMMIT",
    )
    try:
        with server.connect() as connection:
            # GO is a sqlcmd/SSMS batch separator, not a SQL statement.
            for batch in re.split(r"^GO\s*$", script, flags=re.MULTILINE):
                if batch.strip():
                    connection.exec_driver_sql(batch)
    finally:
        server.dispose()
