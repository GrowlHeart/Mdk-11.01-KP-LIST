-- Примеры запросов для объяснения проекта. Изменения данных не выполняются.
USE [library];
GO

-- Экземпляр, открытая база и физические пути файлов.
SELECT SERVERPROPERTY('ServerName') AS server_name, DB_NAME() AS database_name;
SELECT name, type_desc, physical_name FROM sys.database_files;
GO

-- Восемь таблиц проекта.
SELECT name AS table_name
FROM sys.tables
WHERE is_ms_shipped = 0
ORDER BY name;
GO

-- Каталог с данными из справочников (JOIN).
SELECT b.id, b.title, a.name AS author, g.name AS genre,
       p.name AS publisher, b.year, b.available_copies
FROM dbo.books AS b
JOIN dbo.authors AS a ON a.name = b.author
JOIN dbo.genres AS g ON g.name = b.genre
LEFT JOIN dbo.publishers AS p ON p.name = b.publisher
ORDER BY b.title;
GO

-- Активные выдачи с читателем и названием книги.
SELECT l.id, u.name AS reader, b.title, l.borrowed_at,
       DATEADD(DAY, 21, l.borrowed_at) AS due_date
FROM dbo.loans AS l
JOIN dbo.users AS u ON u.id = l.user_id
JOIN dbo.books AS b ON b.id = l.book_id
WHERE l.returned_at IS NULL
ORDER BY l.borrowed_at DESC;
GO

-- Сколько активных выдач у каждого читателя (GROUP BY).
SELECT u.id, u.name, COUNT(l.id) AS active_loans
FROM dbo.users AS u
LEFT JOIN dbo.loans AS l ON l.user_id = u.id AND l.returned_at IS NULL
WHERE u.role = N'reader'
GROUP BY u.id, u.name
ORDER BY active_loans DESC;
GO

-- Избранное читателей.
SELECT u.name AS reader, b.title, f.created_at
FROM dbo.favorites AS f
JOIN dbo.users AS u ON u.id = f.user_id
JOIN dbo.books AS b ON b.id = f.book_id
ORDER BY f.created_at DESC;
GO
