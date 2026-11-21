import sqlite3
from database.connection import get_connection


def add_attendance(student_id, course_id, attendance_date, status):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO attendance (student_id, course_id, attendance_date, status) VALUES (?, ?, ?, ?)",
            (student_id, course_id, attendance_date, status),
        )
        conn.commit()
        return True, "Yoklama kaydı başarıyla eklendi."
    except sqlite3.IntegrityError:
        return False, "Bu öğrenci için bu derste ve tarihte zaten yoklama kaydı var!"
    finally:
        conn.close()

def get_all_attendance():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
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

    cursor.execute(query)
    attendance_records = cursor.fetchall()
    conn.close()
    return attendance_records

def delete_attendance(attendance_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM attendance WHERE id = ?", (attendance_id,))
    conn.commit()
    conn.close()
    return True, "Yoklama kaydı başarıyla silindi."

def get_dashboard_stats():
    conn = get_connection()
    cursor = conn.cursor()

    # Count total students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Count total courses
    cursor.execute("SELECT COUNT(*) FROM courses")
    total_courses = cursor.fetchone()[0]

    # Count unique attendance sessions (distinct course + date combinations) for the card
    cursor.execute("SELECT COUNT(DISTINCT course_id || '-' || attendance_date) FROM attendance")
    total_sessions = cursor.fetchone()[0]

    # Count total individual attendance rows to calculate overall percentage accurately
    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_records = cursor.fetchone()[0]

    # Count total 'Present' records
    cursor.execute("SELECT COUNT(*) FROM attendance WHERE status = 'Present'")
    total_present = cursor.fetchone()[0]

    # Calculate overall attendance percentage
    attendance_rate = round((total_present / total_records) * 100, 1) if total_records > 0 else 0

    conn.close()
    return total_students, total_courses, total_sessions, attendance_rate


def get_recent_attendance(limit=5):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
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
    """
    cursor.execute(query, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows
    

def get_attendance_summary(student_id=None, course_id=None):
    # Open database connection
    conn = get_connection()
    # Create cursor
    cursor = conn.cursor()

    query = """
        SELECT 
            s.student_no,
            s.first_name || ' ' || s.last_name AS full_name,
            c.course_code || ' - ' || c.course_name AS course_info,
            (SELECT COUNT(DISTINCT a2.attendance_date) FROM attendance a2 WHERE a2.course_id = c.id) AS total_classes,
            SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present_count,
            SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS absent_count
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        JOIN courses c ON a.course_id = c.id
        WHERE 1=1
    """
    params = []

    if student_id is not None:
        query += " AND s.id = ?"
        params.append(student_id)

    if course_id is not None:
        query += " AND c.id = ?"
        params.append(course_id)

    query += """
        GROUP BY s.id, c.id
        ORDER BY s.student_no, c.course_code
    """

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows


# Function to get student IDs who have prior attendance records in a specific course
def get_enrolled_student_ids(course_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT student_id FROM attendance WHERE course_id = ?", (course_id,))
    ids = {row[0] for row in cursor.fetchall()}
    conn.close()
    return ids


# Function to get student IDs whose attendance is already recorded for a specific course and date
def get_recorded_student_ids_for_date(course_id, attendance_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT student_id FROM attendance WHERE course_id = ? AND attendance_date = ?",
        (course_id, attendance_date),
    )
    ids = {row[0] for row in cursor.fetchall()}
    conn.close()
    return ids