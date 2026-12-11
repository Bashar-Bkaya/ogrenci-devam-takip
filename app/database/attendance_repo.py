import sqlite3
from typing import Optional
from database.connection import db_connection


def add_attendance(
    student_id: int, course_id: int, attendance_date: str, status: str
) -> tuple[bool, str]:
    """Record a student's attendance status for a course on a given date."""
    if status not in ("Present", "Absent"):
        return False, "Geçersiz katılım durumu!"

    try:
        with db_connection() as conn:
            conn.execute(
                "INSERT INTO attendance (student_id, course_id, attendance_date, status) VALUES (?, ?, ?, ?)",
                (student_id, course_id, attendance_date, status),
            )
        return True, "Yoklama kaydı başarıyla eklendi."
    except sqlite3.IntegrityError:
        return False, "Bu öğrenci için bu derste ve tarihte zaten yoklama kaydı var!"


def get_all_attendance() -> list[tuple[int, str, str, str, str, str]]:
    """Return all attendance records joined with student and course details."""
    with db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                a.id,
                s.student_no,
                s.first_name || ' ' || s.last_name AS full_name,
                c.course_code || ' - ' || c.course_name AS course_info,
                a.attendance_date,
                a.status
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            JOIN courses c ON a.course_id = c.id
            ORDER BY a.attendance_date DESC, a.id DESC
            """
        )
        return cursor.fetchall()


def delete_attendance(attendance_id: int) -> tuple[bool, str]:
    """Delete an attendance record by ID."""
    with db_connection() as conn:
        conn.execute("DELETE FROM attendance WHERE id = ?", (attendance_id,))
    return True, "Yoklama kaydı başarıyla silindi."


def get_dashboard_stats() -> tuple[int, int, int, float]:
    """Return total students, total courses, distinct sessions, and overall attendance rate."""
    with db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM courses")
        total_courses = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM (SELECT DISTINCT course_id, attendance_date FROM attendance)"
        )
        total_sessions = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM attendance")
        total_records = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM attendance WHERE status = 'Present'")
        total_present = cursor.fetchone()[0]

        attendance_rate = (
            round((total_present / total_records) * 100, 1) if total_records > 0 else 0.0
        )
        return total_students, total_courses, total_sessions, attendance_rate


def get_recent_attendance(limit: int = 5) -> list[tuple[str, str, str, str, str]]:
    """Return the most recent attendance records."""
    with db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                s.student_no,
                s.first_name || ' ' || s.last_name AS full_name,
                c.course_code || ' - ' || c.course_name AS course_info,
                a.attendance_date,
                a.status
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            JOIN courses c ON a.course_id = c.id
            ORDER BY a.id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return cursor.fetchall()


def get_attendance_summary(
    student_id: Optional[int] = None, course_id: Optional[int] = None
) -> list[tuple[str, str, str, int, int, int, int]]:
    """Aggregate attendance counts per student and course with optional filters."""
    with db_connection() as conn:
        cursor = conn.cursor()
        query = """
            SELECT
                s.student_no,
                s.first_name || ' ' || s.last_name AS full_name,
                c.course_code || ' - ' || c.course_name AS course_info,
                c.total_sessions,
                SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present_count,
                SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS absent_count,
                c.allowed_absences
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            JOIN courses c ON a.course_id = c.id
            WHERE 1=1
        """
        params: list[int] = []

        if student_id is not None:
            query += " AND s.id = ?"
            params.append(student_id)

        if course_id is not None:
            query += " AND c.id = ?"
            params.append(course_id)

        query += """
            GROUP BY s.id, c.id, c.total_sessions, c.allowed_absences
            ORDER BY s.student_no, c.course_code
        """

        cursor.execute(query, params)
        return cursor.fetchall()


def get_enrolled_student_ids(course_id: int) -> set[int]:
    """Return student IDs who have prior attendance records in the given course."""
    with db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT DISTINCT student_id FROM attendance WHERE course_id = ?", (course_id,)
        )
        return {row[0] for row in cursor.fetchall()}


def get_recorded_student_ids_for_date(course_id: int, attendance_date: str) -> set[int]:
    """Return student IDs whose attendance is already recorded for the course and date."""
    with db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT student_id FROM attendance WHERE course_id = ? AND attendance_date = ?",
            (course_id, attendance_date),
        )
        return {row[0] for row in cursor.fetchall()}
