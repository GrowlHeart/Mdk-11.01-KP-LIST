-- name: report
SELECT l.id, u.name AS reader, b.title AS book, l.borrowed_at, l.returned_at
FROM dbo.loans AS l
JOIN dbo.users AS u ON u.id = l.user_id
JOIN dbo.books AS b ON b.id = l.book_id
WHERE l.borrowed_at >= :since AND l.borrowed_at < :until
ORDER BY l.borrowed_at DESC, l.id DESC;

-- name: active
SELECT l.*, b.title AS book_title, b.author AS book_author, b.genre AS book_genre, u.name AS user_name, u.email AS user_email, u.role AS user_role FROM dbo.loans l JOIN dbo.books b ON b.id = l.book_id JOIN dbo.users u ON u.id = l.user_id WHERE l.returned_at IS NULL AND (:all_users = 1 OR l.user_id = :user_id) ORDER BY l.borrowed_at DESC;

-- name: history
SELECT l.*, b.title AS book_title, b.author AS book_author, b.genre AS book_genre,
       u.name AS user_name, u.email AS user_email, u.role AS user_role
FROM dbo.loans l JOIN dbo.books b ON b.id = l.book_id JOIN dbo.users u ON u.id = l.user_id
WHERE l.user_id = :user_id AND l.returned_at IS NOT NULL
ORDER BY l.returned_at DESC, l.id DESC;

-- name: has_active
SELECT TOP (1) id FROM dbo.loans WHERE user_id = :user_id AND book_id = :book_id AND returned_at IS NULL;

-- name: get
SELECT * FROM dbo.loans WHERE id = :id;

-- name: add
INSERT INTO dbo.loans (user_id, book_id, borrowed_at) OUTPUT INSERTED.id VALUES (:user_id, :book_id, GETUTCDATE());

-- name: return
UPDATE dbo.loans SET returned_at = GETUTCDATE() WHERE id = :id;
