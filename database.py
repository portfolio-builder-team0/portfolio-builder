"""Persistence layer: SQLite connection, transactions and data access.

Rules followed in this module
* It is the only module that contains SQL.
* Every value is passed with ? placeholders (parameterized SQL), never with
  f-strings, so user input cannot change the meaning of a query.
* Work happens inside transaction(): it commits when the block succeeds and
  rolls back when anything fails, so a multi-step operation is all-or-nothing.
* sqlite3 errors are turned into DatabaseError, whose message is safe to show
  to users (no table names, paths or SQL).
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from models import DROP_SQL, PROFILE_ID, SCHEMA_SQL

_db_path = Path(__file__).with_name("portfolio.db")


class DatabaseError(Exception):
    """The database could not complete the request. Nothing was saved."""


def configure(path):
    """Choose the SQLite file to use (called once by app.create_app)."""
    global _db_path
    _db_path = Path(path)


@contextmanager
def transaction():
    """Open a connection, commit on success, roll back on failure, then close."""
    try:
        conn = sqlite3.connect(_db_path)
    except sqlite3.Error as error:
        raise DatabaseError("The database could not be opened.") from error

    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
        conn.commit()
    except sqlite3.Error as error:
        conn.rollback()
        raise DatabaseError(
            "The database could not complete the request. No changes were saved."
        ) from error
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Create the tables if they do not exist yet."""
    with transaction() as conn:
        conn.executescript(SCHEMA_SQL)


def reset_db():
    """Delete all tables and create them again (used by seed.py --reset)."""
    with transaction() as conn:
        conn.executescript(DROP_SQL)
        conn.executescript(SCHEMA_SQL)


# ---------------------------------------------------------------- profile

def get_profile(conn):
    row = conn.execute(
        "SELECT id, full_name, major, email, about FROM profile WHERE id = ?",
        (PROFILE_ID,),
    ).fetchone()
    return dict(row) if row else None


def save_profile(conn, data):
    """Insert the profile, or update it if it already exists."""
    conn.execute(
        """
        INSERT INTO profile (id, full_name, major, email, about)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            full_name = excluded.full_name,
            major     = excluded.major,
            email     = excluded.email,
            about     = excluded.about
        """,
        (PROFILE_ID, data["full_name"], data["major"], data["email"], data["about"]),
    )


# ---------------------------------------------------------------- projects

def list_projects(conn):
    rows = conn.execute(
        """
        SELECT id, profile_id, name, description, year, technologies, link
        FROM projects
        WHERE profile_id = ?
        ORDER BY year DESC, id DESC
        """,
        (PROFILE_ID,),
    ).fetchall()
    return [dict(row) for row in rows]


def get_project(conn, project_id):
    row = conn.execute(
        """
        SELECT id, profile_id, name, description, year, technologies, link
        FROM projects
        WHERE id = ? AND profile_id = ?
        """,
        (project_id, PROFILE_ID),
    ).fetchone()
    return dict(row) if row else None


def count_projects(conn):
    return conn.execute(
        "SELECT COUNT(*) FROM projects WHERE profile_id = ?", (PROFILE_ID,)
    ).fetchone()[0]


def insert_project(conn, data):
    cursor = conn.execute(
        """
        INSERT INTO projects (profile_id, name, description, year, technologies, link)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            PROFILE_ID,
            data["name"],
            data["description"],
            data["year"],
            data["technologies"],
            data["link"],
        ),
    )
    return cursor.lastrowid


def update_project(conn, project_id, data):
    cursor = conn.execute(
        """
        UPDATE projects
        SET name = ?, description = ?, year = ?, technologies = ?, link = ?
        WHERE id = ? AND profile_id = ?
        """,
        (
            data["name"],
            data["description"],
            data["year"],
            data["technologies"],
            data["link"],
            project_id,
            PROFILE_ID,
        ),
    )
    return cursor.rowcount


def delete_project(conn, project_id):
    cursor = conn.execute(
        "DELETE FROM projects WHERE id = ? AND profile_id = ?",
        (project_id, PROFILE_ID),
    )
    return cursor.rowcount


# ---------------------------------------------------- published portfolios

def get_publication(conn):
    row = conn.execute(
        """
        SELECT public_slug, visibility, access_code, published_at
        FROM published_portfolios
        WHERE profile_id = ?
        """,
        (PROFILE_ID,),
    ).fetchone()
    return dict(row) if row else None


def get_publication_by_slug(conn, public_slug):
    row = conn.execute(
        """
        SELECT profile_id, public_slug, visibility, access_code, published_at
        FROM published_portfolios
        WHERE public_slug = ?
        """,
        (public_slug,),
    ).fetchone()
    return dict(row) if row else None


def insert_publication(conn, public_slug):
    conn.execute(
        "INSERT INTO published_portfolios (profile_id, public_slug) VALUES (?, ?)",
        (PROFILE_ID, public_slug),
    )


def update_visibility(conn, visibility, access_code):
    cursor = conn.execute(
        """
        UPDATE published_portfolios
        SET visibility = ?, access_code = ?
        WHERE profile_id = ?
        """,
        (visibility, access_code, PROFILE_ID),
    )
    return cursor.rowcount


def delete_publication(conn):
    cursor = conn.execute(
        "DELETE FROM published_portfolios WHERE profile_id = ?", (PROFILE_ID,)
    )
    return cursor.rowcount
