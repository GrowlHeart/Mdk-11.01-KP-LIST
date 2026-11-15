-- name: search
SELECT * FROM dbo.books WHERE (:has_query = 0 OR LOWER(title) LIKE LOWER(:pattern) ESCAPE '/' OR LOWER(author) LIKE LOWER(:pattern) ESCAPE '/') AND (:has_genre = 0 OR genre = :genre) ORDER BY featured DESC, title;

-- name: featured
SELECT TOP (:limit) * FROM dbo.books WHERE featured = 1 ORDER BY title;

-- name: get
SELECT * FROM dbo.books WHERE id = :id;

-- name: get_for_update
SELECT * FROM dbo.books WITH (UPDLOCK, HOLDLOCK) WHERE id = :id;

-- name: genres
SELECT DISTINCT genre FROM dbo.books ORDER BY genre;

-- name: add
INSERT INTO dbo.books (title, author, genre, publisher, year, description, total_copies, available_copies, featured) OUTPUT INSERTED.id VALUES (:title, :author, :genre, :publisher, :year, :description, :total_copies, :available_copies, :featured);

-- name: change_available
UPDATE dbo.books SET available_copies = available_copies + :amount WHERE id = :id;

-- name: update
UPDATE dbo.books
SET title = :title, author = :author, genre = :genre, publisher = :publisher,
    year = :year, description = :description, total_copies = :total_copies,
    available_copies = :available_copies
WHERE id = :id;

-- name: has_loan_history
SELECT TOP (1) id FROM dbo.loans WHERE book_id = :id;

-- name: remove
DELETE FROM dbo.books WHERE id = :id;
