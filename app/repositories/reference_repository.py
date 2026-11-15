from app.queries import query
from sqlalchemy.orm import Session
from app.models import Author, Genre, Publisher


class ReferenceRepository:
    def __init__(self, session: Session):
        self.session = session

    def ensure(self, model, name: str) -> None:
        table = {Author: "authors", Genre: "genres", Publisher: "publishers"}[model]
        self.session.execute(query("references", table), {"name": name})
