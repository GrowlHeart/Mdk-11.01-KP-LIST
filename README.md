# ЛИСТ — городская библиотека

**Каталог книг, читательский кабинет и управление библиотекой в одном веб-приложении.**

Учебный проект на FastAPI и SQL Server: от поиска книги до учёта выдачи, возврата и выгрузки отчётов.

`Python` · `FastAPI` · `SQLAlchemy` · `SQL Server` · `Jinja2` · `Docker Compose`

## Что умеет система

- Каталог с поиском и фильтрацией по жанру, страницы отдельных книг.
- Регистрация и вход, читательский профиль и избранное.
- Выдача и возврат книг, учёт доступных экземпляров.
- Административный и библиотечный интерфейсы.
- Отчёты с экспортом в **PDF, Word и TXT**.
- JSON API каталога, профиля и активных выдач.

## Быстрый запуск через Docker

Нужны Git, Docker и Docker Compose. Образ SQL Server рассчитан на совместимую платформу x86-64.

```bash
git clone https://github.com/GrowlHeart/Mdk-11.01-KP-LIST.git
cd Mdk-11.01-KP-LIST
```

Создайте локальный `.env` со значениями для Docker:

```dotenv
MSSQL_PASSWORD=your-strong-local-password
SECRET_KEY=your-long-random-local-session-key
```

Пароль SQL Server должен соответствовать требованиям сложности SQL Server. Используйте собственные значения вместо примеров.

```bash
docker compose up --build
```

Приложение: **http://localhost:8000** · Документация API: **http://localhost:8000/docs**

При первом запуске база и демонстрационные записи инициализируются приложением. В `compose.yaml` веб-сервис и SQL Server привязаны к localhost.

Остановка с сохранением данных:

```bash
docker compose down
```

## Локальный запуск с SQL Server на Windows

Используйте Python 3.12, установленный SQL Server и ODBC Driver 18 for SQL Server.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

В `.env` укажите собственный экземпляр SQL Server через `MSSQL_SERVER`, имя базы и `SECRET_KEY`. Шаблон использует Windows-аутентификацию. Затем:

```powershell
uvicorn app.main:app --reload
```

## Демонстрационные аккаунты

В `app/seed.py` определены локальные учебные аккаунты администратора и читателя. Они предназначены для знакомства с интерфейсом. Перед сетевым развёртыванием замените демонстрационные учётные записи, задайте собственные секреты и проверьте параметры сессии и HTTPS.

## Архитектура

```mermaid
flowchart LR
    Browser[Браузер / API-клиент] --> Routes[FastAPI: маршруты]
    Routes --> Services[Сервисы]
    Services --> Repositories[Репозитории]
    Repositories --> SQL[(SQL Server)]
    Routes --> Templates[Jinja2: интерфейс]
```

| Каталог | Назначение |
| --- | --- |
| `app/routers/` | Страницы, авторизация, API и панели управления |
| `app/services/` | Логика каталога, пользователей, выдачи и отчётов |
| `app/repositories/` | Доступ к данным |
| `app/schemas/` | Pydantic-схемы |
| `app/templates/` | HTML-шаблоны |
| `app/static/` | Стили, изображения и локальные шрифты |
| `sql/` | Схема базы и SQL-запросы |

## API

| Метод | Путь | Назначение |
| --- | --- | --- |
| GET | `/api/books` | Каталог; параметры `q` и `genre` |
| GET | `/api/books/{book_id}` | Карточка книги |
| GET | `/api/me` | Текущий авторизованный пользователь |
| GET | `/api/me/loans` | Активные выдачи текущего читателя |

## Статус проекта

Учебное приложение. Это описание подготовлено по исходному коду; оно не означает, что выполнены автоматические тесты или проверено промышленное развёртывание.
