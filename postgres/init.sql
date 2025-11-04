-- postgres/init.sql
CREATE TABLE IF NOT EXISTS movies (
    rank INTEGER PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    year INTEGER,
    rating DECIMAL(3,1),
    duration VARCHAR(20),
    genres TEXT,
    certificate VARCHAR(20),
    description TEXT,
    imdb_url TEXT,
    image_url TEXT
);

-- Índices para mejorar rendimiento
CREATE INDEX IF NOT EXISTS idx_movies_title ON movies(title);
CREATE INDEX IF NOT EXISTS idx_movies_rating ON movies(rating);
CREATE INDEX IF NOT EXISTS idx_movies_year ON movies(year);
CREATE INDEX IF NOT EXISTS idx_movies_genres ON movies(genres);
