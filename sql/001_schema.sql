IF DB_ID(N'library') IS NULL
    EXEC(N'CREATE DATABASE [library]');
GO
USE [library];
GO

IF OBJECT_ID(N'dbo.roles', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.roles (
        code NVARCHAR(20) NOT NULL CONSTRAINT pk_roles PRIMARY KEY,
        title NVARCHAR(80) NOT NULL
    );
END;
GO

IF OBJECT_ID(N'dbo.authors', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.authors (
        name NVARCHAR(180) NOT NULL CONSTRAINT pk_authors PRIMARY KEY
    );
END;
GO

IF OBJECT_ID(N'dbo.genres', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.genres (
        name NVARCHAR(80) NOT NULL CONSTRAINT pk_genres PRIMARY KEY
    );
END;
GO

IF OBJECT_ID(N'dbo.publishers', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.publishers (
        name NVARCHAR(180) NOT NULL CONSTRAINT pk_publishers PRIMARY KEY
    );
END;
GO

IF OBJECT_ID(N'dbo.users', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.users (
        id INT IDENTITY(1, 1) NOT NULL CONSTRAINT pk_users PRIMARY KEY,
        name NVARCHAR(120) NOT NULL,
        email NVARCHAR(255) NOT NULL,
        password_hash NVARCHAR(255) NOT NULL,
        role NVARCHAR(20) NOT NULL CONSTRAINT df_users_role DEFAULT N'reader',
        created_at DATETIME NOT NULL CONSTRAINT df_users_created_at DEFAULT GETUTCDATE(),
        CONSTRAINT fk_users_role FOREIGN KEY (role) REFERENCES dbo.roles (code)
    );
END;
GO

IF OBJECT_ID(N'dbo.books', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.books (
        id INT IDENTITY(1, 1) NOT NULL CONSTRAINT pk_books PRIMARY KEY,
        title NVARCHAR(240) NOT NULL,
        author NVARCHAR(180) NOT NULL,
        genre NVARCHAR(80) NOT NULL,
        publisher NVARCHAR(180) NULL,
        year INT NOT NULL,
        description NVARCHAR(2000) NOT NULL CONSTRAINT df_books_description DEFAULT N'',
        total_copies INT NOT NULL CONSTRAINT df_books_total DEFAULT 1,
        available_copies INT NOT NULL CONSTRAINT df_books_available DEFAULT 1,
        view_count INT NOT NULL CONSTRAINT df_books_view_count DEFAULT 0,
        featured BIT NOT NULL CONSTRAINT df_books_featured DEFAULT 0,
        CONSTRAINT fk_books_author FOREIGN KEY (author) REFERENCES dbo.authors (name),
        CONSTRAINT fk_books_genre FOREIGN KEY (genre) REFERENCES dbo.genres (name),
        CONSTRAINT fk_books_publisher FOREIGN KEY (publisher) REFERENCES dbo.publishers (name)
    );
END;
GO

IF COL_LENGTH(N'dbo.books', N'view_count') IS NULL
    ALTER TABLE dbo.books ADD view_count INT NOT NULL CONSTRAINT df_books_view_count DEFAULT 0;
GO

IF OBJECT_ID(N'dbo.loans', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.loans (
        id INT IDENTITY(1, 1) NOT NULL CONSTRAINT pk_loans PRIMARY KEY,
        user_id INT NOT NULL,
        book_id INT NOT NULL,
        borrowed_at DATETIME NOT NULL CONSTRAINT df_loans_borrowed_at DEFAULT GETUTCDATE(),
        returned_at DATETIME NULL,
        CONSTRAINT fk_loans_user FOREIGN KEY (user_id) REFERENCES dbo.users (id),
        CONSTRAINT fk_loans_book FOREIGN KEY (book_id) REFERENCES dbo.books (id)
    );
END;
GO

IF OBJECT_ID(N'dbo.favorites', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.favorites (
        user_id INT NOT NULL,
        book_id INT NOT NULL,
        created_at DATETIME NOT NULL CONSTRAINT df_favorites_created_at DEFAULT GETUTCDATE(),
        note NVARCHAR(300) NOT NULL CONSTRAINT df_favorites_note DEFAULT N'',
        CONSTRAINT pk_favorites PRIMARY KEY (user_id, book_id),
        CONSTRAINT fk_favorites_user FOREIGN KEY (user_id) REFERENCES dbo.users (id),
        CONSTRAINT fk_favorites_book FOREIGN KEY (book_id) REFERENCES dbo.books (id)
    );
END;
GO

IF COL_LENGTH(N'dbo.favorites', N'note') IS NULL
    ALTER TABLE dbo.favorites ADD note NVARCHAR(300) NOT NULL CONSTRAINT df_favorites_note DEFAULT N'';
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.users') AND name = N'ix_users_email')
    CREATE UNIQUE INDEX ix_users_email ON dbo.users (email);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.books') AND name = N'ix_books_title')
    CREATE INDEX ix_books_title ON dbo.books (title);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.books') AND name = N'ix_books_author')
    CREATE INDEX ix_books_author ON dbo.books (author);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.loans') AND name = N'ix_loans_user_id')
    CREATE INDEX ix_loans_user_id ON dbo.loans (user_id);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.loans') AND name = N'ix_loans_book_id')
    CREATE INDEX ix_loans_book_id ON dbo.loans (book_id);
GO
