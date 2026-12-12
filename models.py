"""Data model (database schema) for Portfolio Builder.

Entities and relationships
--------------------------
    profile 1 ───< projects              one profile owns many projects
    profile 1 ───o published_portfolios  a profile has at most one public link

* profile               The portfolio owner. The app serves one owner, so the
                        table holds a single row whose id is always 1.
* projects              Main CRUD entity. Every project belongs to the profile
                        through the foreign key profile_id.
* published_portfolios  Created by the "publish" business operation. It stores
                        the random link (public_slug) and who may open it:
                          public  anyone with the link
                          code    only visitors who enter the access code
                          hidden  the link is kept, but nobody can open it

The tables are created by database.init_db(). Run `python seed.py --reset`
to rebuild them with synthetic sample data.
"""

PROFILE_ID = 1

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS profile (
    id         INTEGER PRIMARY KEY CHECK (id = 1),
    full_name  TEXT    NOT NULL,
    major      TEXT    NOT NULL,
    email      TEXT    NOT NULL,
    about      TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS projects (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id   INTEGER NOT NULL
                 REFERENCES profile(id) ON DELETE CASCADE,
    name         TEXT    NOT NULL,
    description  TEXT    NOT NULL,
    year         INTEGER NOT NULL CHECK (year BETWEEN 2000 AND 2100),
    technologies TEXT    NOT NULL DEFAULT '',
    link         TEXT    NOT NULL DEFAULT '',
    created_at   TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS published_portfolios (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id   INTEGER NOT NULL UNIQUE
                 REFERENCES profile(id) ON DELETE CASCADE,
    public_slug  TEXT    NOT NULL UNIQUE,
    visibility   TEXT    NOT NULL DEFAULT 'public'
                 CHECK (visibility IN ('public', 'code', 'hidden')),
    access_code  TEXT,
    published_at TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (visibility <> 'code' OR access_code IS NOT NULL)
);
"""

DROP_SQL = """
DROP TABLE IF EXISTS published_portfolios;
DROP TABLE IF EXISTS projects;
DROP TABLE IF EXISTS profile;
"""
