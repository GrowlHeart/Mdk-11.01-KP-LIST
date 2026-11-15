-- name: authors
IF NOT EXISTS (SELECT 1 FROM dbo.authors WITH (UPDLOCK, HOLDLOCK) WHERE name = :name) INSERT INTO dbo.authors (name) VALUES (:name);

-- name: genres
IF NOT EXISTS (SELECT 1 FROM dbo.genres WITH (UPDLOCK, HOLDLOCK) WHERE name = :name) INSERT INTO dbo.genres (name) VALUES (:name);

-- name: publishers
IF NOT EXISTS (SELECT 1 FROM dbo.publishers WITH (UPDLOCK, HOLDLOCK) WHERE name = :name) INSERT INTO dbo.publishers (name) VALUES (:name);
