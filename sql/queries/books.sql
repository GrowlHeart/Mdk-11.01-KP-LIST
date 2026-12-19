-- name: search
DECLARE @catalog_sort NVARCHAR(16) = :sort;
SELECT b.*
FROM dbo.books AS b
LEFT JOIN (
    SELECT book_id, COUNT(*) AS favorite_count
    FROM dbo.favorites
    GROUP BY book_id
) AS popularity ON popularity.book_id = b.id
WHERE (:has_query = 0 OR LOWER(b.title) LIKE LOWER(:pattern) ESCAPE '/' OR LOWER(b.author) LIKE LOWER(:pattern) ESCAPE '/')
  AND (:has_genre = 0 OR b.genre = :genre)
  AND (:available = 0 OR b.available_copies > 0)
ORDER BY
    CASE WHEN @catalog_sort = 'popular' THEN b.view_count + COALESCE(popularity.favorite_count, 0) END DESC,
    CASE WHEN @catalog_sort = 'newest' THEN b.year END DESC,
    CASE WHEN @catalog_sort = 'author' THEN b.author END ASC,
    b.title ASC, b.id ASC;

-- name: featured
SELECT TOP (:limit) * FROM dbo.books WHERE featured = 1 ORDER BY title;

-- name: get
SELECT * FROM dbo.books WHERE id = :id;

-- name: increment_views
UPDATE dbo.books SET view_count = view_count + 1 WHERE id = :id;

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
