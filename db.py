"""All database work lives here: connect, create tables, insert, update and query with SQL."""

import sqlite3
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).parent / "study.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def get_connection():
    """Open a connection to the SQLite file (it is created if it doesn't exist)."""
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create the tables and add my first material if the table is empty."""
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text())
        count = conn.execute("SELECT COUNT(*) FROM materials").fetchone()[0]
        if count == 0:
            conn.execute(
                "INSERT INTO materials (name, done, total) VALUES (?, ?, ?)",
                ("TM256 Cyber Security blocks", 0, 5),
            )


# ---------- sessions ----------

def add_session(study_date, subject, minutes, note, pushed):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO sessions (study_date, subject, minutes, note, pushed_to_github)
               VALUES (?, ?, ?, ?, ?)""",
            (study_date.isoformat(), subject, minutes, note, int(pushed)),
        )


def delete_session(session_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))


def all_sessions():
    """Every session, newest first."""
    with get_connection() as conn:
        return pd.read_sql_query(
            """SELECT id, study_date, subject, minutes, note, pushed_to_github
               FROM sessions
               ORDER BY study_date DESC, id DESC""",
            conn,
        )


def minutes_per_day():
    """Total minutes for each day I studied."""
    with get_connection() as conn:
        return pd.read_sql_query(
            """SELECT study_date, SUM(minutes) AS minutes
               FROM sessions
               GROUP BY study_date
               ORDER BY study_date""",
            conn,
        )


def minutes_per_subject():
    """Total minutes for each subject, biggest first."""
    with get_connection() as conn:
        return pd.read_sql_query(
            """SELECT subject, SUM(minutes) AS minutes
               FROM sessions
               GROUP BY subject
               ORDER BY minutes DESC""",
            conn,
        )


def last_14_days_by_subject():
    """Minutes per day and subject for the last 14 days (for the stacked chart)."""
    start = (date.today() - timedelta(days=13)).isoformat()
    with get_connection() as conn:
        return pd.read_sql_query(
            """SELECT study_date, subject, SUM(minutes) AS minutes
               FROM sessions
               WHERE study_date >= ?
               GROUP BY study_date, subject""",
            conn,
            params=(start,),
        )


def minutes_since(start_date):
    """Total minutes from a given date until today."""
    with get_connection() as conn:
        result = conn.execute(
            "SELECT COALESCE(SUM(minutes), 0) FROM sessions WHERE study_date >= ?",
            (start_date.isoformat(),),
        ).fetchone()
    return result[0]


# ---------- materials ----------

def all_materials():
    with get_connection() as conn:
        return pd.read_sql_query("SELECT id, name, done, total FROM materials ORDER BY id", conn)


def add_material(name, total):
    with get_connection() as conn:
        conn.execute("INSERT INTO materials (name, total) VALUES (?, ?)", (name, total))


def change_material(material_id, step):
    """Add +1 or -1 to 'done', but never below 0 or above 'total'."""
    with get_connection() as conn:
        conn.execute(
            """UPDATE materials
               SET done = MAX(0, MIN(total, done + ?))
               WHERE id = ?""",
            (step, material_id),
        )


def delete_material(material_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM materials WHERE id = ?", (material_id,))
