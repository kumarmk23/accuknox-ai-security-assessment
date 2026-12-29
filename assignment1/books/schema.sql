CREATE TABLE IF NOT EXISTS books (
    work_key TEXT PRIMARY KEY NOT NULL,
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    author TEXT,
    publication_year INTEGER
);
