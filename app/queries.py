from functools import lru_cache
from pathlib import Path

from sqlalchemy import text


@lru_cache
def load_queries(group: str):
    path = Path(__file__).resolve().parent.parent / "sql" / "queries" / f"{group}.sql"
    queries = {}
    for section in path.read_text(encoding="utf-8").split("-- name: ")[1:]:
        name, sql = section.split("\n", 1)
        queries[name.strip()] = text(sql.strip())
    return queries


def query(group: str, name: str):
    return load_queries(group)[name]
