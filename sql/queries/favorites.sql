-- name: get
SELECT * FROM dbo.favorites WHERE user_id = :user_id AND book_id = :book_id;

-- name: books
SELECT b.*, f.note FROM dbo.books b JOIN dbo.favorites f ON f.book_id = b.id WHERE f.user_id = :user_id ORDER BY f.created_at DESC, b.title;

-- name: add
INSERT INTO dbo.favorites (user_id, book_id, created_at) VALUES (:user_id, :book_id, GETUTCDATE());

-- name: remove
DELETE FROM dbo.favorites WHERE user_id = :user_id AND book_id = :book_id;

-- name: update_note
UPDATE dbo.favorites SET note = :note WHERE user_id = :user_id AND book_id = :book_id;

-- name: remove_for_book
DELETE FROM dbo.favorites WHERE book_id = :book_id;
