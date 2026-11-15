import os
import re

from dotenv import load_dotenv
from sqlalchemy.engine import URL, make_url

load_dotenv()


class Settings:
    def __init__(self) -> None:
        auth = os.getenv("MSSQL_AUTH", "sql").strip().lower()
        if os.getenv("DATABASE_URL"):
            self.database_url = make_url(os.environ["DATABASE_URL"])
        elif auth == "windows":
            self.database_url = URL.create(
                "mssql+pyodbc",
                host=os.getenv("MSSQL_SERVER", r".\LIST"),
                query={
                    "driver": os.getenv("MSSQL_ODBC_DRIVER", "ODBC Driver 18 for SQL Server"),
                    "TrustServerCertificate": os.getenv("MSSQL_TRUST_SERVER_CERTIFICATE", "no"),
                },
            )
        elif auth == "sql":
            self.database_url = URL.create(
                "mssql+pymssql",
                username=os.getenv("MSSQL_USER", "sa"),
                password=os.getenv("MSSQL_PASSWORD", "LibraryPass2026!"),
                host=os.getenv("MSSQL_HOST", "localhost"),
                port=int(os.getenv("MSSQL_PORT", "1433")),
                database=os.getenv("MSSQL_DATABASE", "library"),
            )
        else:
            raise ValueError("MSSQL_AUTH должен быть windows или sql.")
        self.database_name = os.getenv(
            "MSSQL_DATABASE", self.database_url.database or "library"
        )
        if not re.fullmatch(r"[A-Za-z0-9_]+", self.database_name):
            raise ValueError("В имени базы допустимы только латинские буквы, цифры и _.")
        if self.database_name.lower() in {"master", "model", "msdb", "tempdb"}:
            raise ValueError("Для библиотеки нужна отдельная база, например library.")
        self.database_url = self.database_url.set(database=self.database_name)
        self.secret_key = os.getenv(
            "SECRET_KEY", "local-development-key-change-me"
        )


settings = Settings()
