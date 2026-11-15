-- name: role
IF NOT EXISTS (SELECT 1 FROM dbo.roles WHERE code = :code) INSERT INTO dbo.roles (code, title) VALUES (:code, :title);

-- name: book_count
SELECT COUNT(*) FROM dbo.books;

-- name: roles_exist
SELECT TOP (1) code FROM dbo.roles;

-- name: admin_email
UPDATE dbo.users SET email = N'admin@list.local'
WHERE email = N'admin' AND role = N'admin'
AND NOT EXISTS (SELECT 1 FROM dbo.users WHERE email = N'admin@list.local');
