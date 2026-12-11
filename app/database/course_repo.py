import sqlite3
from database.connection import db_connection


def add_course(
    course_code: str, course_name: str, total_sessions: int, allowed_absences: int
) -> tuple[bool, str]:
    """Insert a new course record with session and absence limits."""
    if total_sessions <= 0:
        return False, "Toplam oturum sayısı 0'dan büyük olmalıdır!"
    if allowed_absences < 0:
        return False, "Devamsızlık hakkı negatif olamaz!"
    if allowed_absences > total_sessions:
        return False, "Devamsızlık hakkı toplam oturum sayısından fazla olamaz!"

    try:
        with db_connection() as conn:
            conn.execute(
                """
                INSERT INTO courses (course_code, course_name, total_sessions, allowed_absences)
                VALUES (?, ?, ?, ?)
                """,
                (course_code, course_name, total_sessions, allowed_absences),
            )
        return True, "Ders başarıyla eklendi."
    except sqlite3.IntegrityError:
        return False, "Bu ders kodu zaten kayıtlı!"


def get_all_courses(search_text: str = "") -> list[tuple[int, str, str, int, int]]:
    """Return all courses, optionally filtered by code or name."""
    with db_connection() as conn:
        cursor = conn.cursor()
        if search_text:
            pattern = f"%{search_text}%"
            cursor.execute(
                """
                SELECT id, course_code, course_name, total_sessions, allowed_absences
                FROM courses
                WHERE course_code LIKE ? OR course_name LIKE ?
                ORDER BY id DESC
                """,
                (pattern, pattern),
            )
        else:
            cursor.execute(
                """
                SELECT id, course_code, course_name, total_sessions, allowed_absences
                FROM courses
                ORDER BY id DESC
                """
            )
        return cursor.fetchall()


def update_course(
    course_id: int,
    course_code: str,
    course_name: str,
    total_sessions: int,
    allowed_absences: int,
) -> tuple[bool, str]:
    """Update an existing course's details by ID."""
    if total_sessions <= 0:
        return False, "Toplam oturum sayısı 0'dan büyük olmalıdır!"
    if allowed_absences < 0:
        return False, "Devamsızlık hakkı negatif olamaz!"
    if allowed_absences > total_sessions:
        return False, "Devamsızlık hakkı toplam oturum sayısından fazla olamaz!"

    try:
        with db_connection() as conn:
            conn.execute(
                """
                UPDATE courses
                SET course_code = ?, course_name = ?, total_sessions = ?, allowed_absences = ?
                WHERE id = ?
                """,
                (course_code, course_name, total_sessions, allowed_absences, course_id),
            )
        return True, "Ders bilgileri güncellendi."
    except sqlite3.IntegrityError:
        return False, "Bu ders kodu başka bir derse ait!"


def delete_course(course_id: int) -> tuple[bool, str]:
    """Delete a course record by ID."""
    with db_connection() as conn:
        conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    return True, "Ders silindi."
