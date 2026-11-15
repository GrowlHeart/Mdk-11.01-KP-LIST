from app.queries import query
from sqlalchemy.orm import Session

from app.models import Author, Book, Genre, User
from app.repositories.reference_repository import ReferenceRepository
from app.repositories.user_repository import UserRepository
from app.repositories.book_repository import BookRepository
from app.security import hash_password


def seed_demo_data(session: Session) -> None:
    first_run = not session.scalar(query("seed", "roles_exist"))
    for code, title in (("admin", "Администратор"), ("reader", "Читатель")):
        session.execute(query("seed", "role"), {"code": code, "title": title})
    session.execute(query("seed", "admin_email"))
    demo_users = [
        ("Анна — администратор", "admin@list.local", "admin123", "admin"),
        ("Маша — читатель", "reader@list.local", "reader123", "reader"),
    ]
    users = UserRepository(session)
    for name, email, password, role in demo_users:
        if not users.get_by_email(email):
            users.add(User(name=name, email=email, password_hash=hash_password(password), role=role))

    if first_run and session.scalar(query("seed", "book_count")) == 0:
        books = [
            Book(
                title="Пикник на обочине",
                author="Аркадий и Борис Стругацкие",
                genre="Фантастика",
                year=1972,
                description="Зона хранит загадки, которым человечество пока не нашло объяснения. История о любопытстве, надежде и цене желания.",
                total_copies=4,
                available_copies=4,
                featured=True,
            ),
            Book(
                title="Цветы для Элджернона",
                author="Дэниел Киз",
                genre="Современная проза",
                year=1966,
                description="Дневник Чарли Гордона меняется вместе с ним. Тонкая и очень человечная история о памяти, достоинстве и принятии.",
                total_copies=5,
                available_copies=5,
                featured=True,
            ),
            Book(
                title="Норвежский лес",
                author="Харуки Мураками",
                genre="Роман",
                year=1987,
                description="Музыка, взросление и воспоминания о Токио шестидесятых — роман, который читается как тихая прогулка.",
                total_copies=3,
                available_copies=3,
                featured=True,
            ),
            Book(
                title="Книжный вор",
                author="Маркус Зусак",
                genre="Историческая проза",
                year=2005,
                description="История девочки, которая нашла опору в книгах и людях рядом с ней в самое непростое время.",
                total_copies=3,
                available_copies=3,
                featured=True,
            ),
            Book(
                title="Маленький принц",
                author="Антуан де Сент-Экзюпери",
                genre="Сказка",
                year=1943,
                description="Небольшая книга, в которой каждый возраст находит свой разговор о дружбе, заботе и важном.",
                total_copies=6,
                available_copies=6,
                featured=True,
            ),
            Book(
                title="Дом, в котором…",
                author="Мариам Петросян",
                genre="Фэнтези",
                year=2009,
                description="Целый мир за дверями интерната, населённый собственными правилами, легендами и голосами.",
                total_copies=2,
                available_copies=2,
            ),
        ]
        references = ReferenceRepository(session)
        for book in books:
            references.ensure(Author, book.author)
            references.ensure(Genre, book.genre)
            BookRepository(session).add(book)
