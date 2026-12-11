import sqlite3
from database.connection import db_connection


def add_student(student_no: str, first_name: str, last_name: str) -> tuple[bool, str]:
    """Insert a new student record."""
    try:
        with db_connection() as conn:
            conn.execute(
                "INSERT INTO students (student_no, first_name, last_name) VALUES (?, ?, ?)",
                (student_no, first_name, last_name),
            )
        return True, "Öğrenci başarıyla eklendi."
    except sqlite3.IntegrityError:
        return False, "Bu öğrenci numarası zaten kayıtlı!"


def get_all_students(search_text: str = "") -> list[tuple[int, str, str, str]]:
    """Return all students, optionally filtered by student number or name."""
    with db_connection() as conn:
        cursor = conn.cursor()
        if search_text:
            pattern = f"%{search_text}%"
            cursor.execute(
                """
                SELECT id, student_no, first_name, last_name
                FROM students
                WHERE student_no LIKE ? OR first_name LIKE ? OR last_name LIKE ?
                ORDER BY id DESC
                """,
                (pattern, pattern, pattern),
            )
        else:
            cursor.execute(
                "SELECT id, student_no, first_name, last_name FROM students ORDER BY id DESC"
            )
        return cursor.fetchall()


def update_student(
    student_id: int, student_no: str, first_name: str, last_name: str
) -> tuple[bool, str]:
    """Update an existing student's details by ID."""
    try:
        with db_connection() as conn:
            conn.execute(
                """
                UPDATE students
                SET student_no = ?, first_name = ?, last_name = ?
                WHERE id = ?
                """,
                (student_no, first_name, last_name, student_id),
            )
        return True, "Öğrenci bilgileri güncellendi."
    except sqlite3.IntegrityError:
        return False, "Bu öğrenci numarası başka bir öğrenciye ait!"


def delete_student(student_id: int) -> tuple[bool, str]:
    """Delete a student record by ID."""
    with db_connection() as conn:
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    return True, "Öğrenci silindi."
