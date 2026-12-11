CREATE TABLE IF NOT EXISTS days (
    id INTEGER PRIMARY KEY CHECK (id BETWEEN 1 AND 7)
);

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    day_id INTEGER NOT NULL REFERENCES days(id) ON DELETE CASCADE,
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    topic TEXT NOT NULL CHECK (length(trim(topic)) > 0),
    minutes INTEGER NOT NULL CHECK (typeof(minutes) = 'integer' AND minutes > 0),
    priority TEXT NOT NULL CHECK (priority IN ('High', 'Medium', 'Low')),
    completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1))
);