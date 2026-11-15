from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.seed import seed_demo_data
from app.sql_schema import apply_schema


engine = create_engine(settings.database_url, pool_pre_ping=True, pool_recycle=1800)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def initialize_database() -> None:
    apply_schema()
    with SessionLocal.begin() as session:
        seed_demo_data(session)


def get_db():
    with SessionLocal() as session:
        yield session
