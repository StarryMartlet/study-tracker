-- Database structure for the study tracker (SQLite)

-- One row = one study session
CREATE TABLE IF NOT EXISTS sessions (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    study_date       TEXT    NOT NULL,              -- 'YYYY-MM-DD'
    subject          TEXT    NOT NULL,              -- SQL, Python, Power BI ...
    minutes          INTEGER NOT NULL CHECK (minutes > 0),
    note             TEXT,                          -- what I did
    pushed_to_github INTEGER NOT NULL DEFAULT 0     -- 1 = yes, 0 = no
);

-- One row = one course / book / module I'm working through
CREATE TABLE IF NOT EXISTS materials (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT    NOT NULL,
    done  INTEGER NOT NULL DEFAULT 0,
    total INTEGER NOT NULL CHECK (total > 0)
);
