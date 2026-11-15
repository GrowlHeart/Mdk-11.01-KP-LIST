-- name: by_email
SELECT * FROM dbo.users WHERE email = :email;

-- name: get
SELECT * FROM dbo.users WHERE id = :id;

-- name: add
INSERT INTO dbo.users (name, email, password_hash, role, created_at) OUTPUT INSERTED.id VALUES (:name, :email, :password_hash, :role, GETUTCDATE());
