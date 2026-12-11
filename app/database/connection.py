from contextlib import contextmanager
import os
import sqlite3
import sys
from typing import Iterator

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

DB_PATH = os.path.join(BASE_DIR, "data", "attendance.db")


def get_connection() -> sqlite3.Connection:
    """Create and return a SQLite connection with foreign keys enabled."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def db_connection() -> Iterator[sqlite3.Connection]:
    """Provide a transactional SQLite connection that always closes safely."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Initialize database tables and apply lightweight schema migrations."""
    with db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_no TEXT NOT NULL UNIQUE,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT NOT NULL UNIQUE,
                course_name TEXT NOT NULL,
                total_sessions INTEGER NOT NULL DEFAULT 14 CHECK(total_sessions > 0),
                allowed_absences INTEGER NOT NULL DEFAULT 3 CHECK(allowed_absences >= 0),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        cursor.execute("PRAGMA table_info(courses)")
        course_columns = {row[1] for row in cursor.fetchall()}
        if "total_sessions" not in course_columns:
            cursor.execute(
                "ALTER TABLE courses ADD COLUMN total_sessions INTEGER NOT NULL DEFAULT 14 CHECK(total_sessions > 0)"
            )
        if "allowed_absences" not in course_columns:
            cursor.execute(
                "ALTER TABLE courses ADD COLUMN allowed_absences INTEGER NOT NULL DEFAULT 3 CHECK(allowed_absences >= 0)"
            )

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                attendance_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
                UNIQUE(student_id, course_id, attendance_date)
            );
        """)
