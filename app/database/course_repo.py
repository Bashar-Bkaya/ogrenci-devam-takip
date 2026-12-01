import sqlite3
# Import get_connection function
from database.connection import get_connection


# Function to insert a new course into the database
def add_course(course_code, course_name, total_sessions, allowed_absences):
    if allowed_absences > total_sessions:
        return False, "Devamsızlık hakkı toplam oturum sayısından fazla olamaz!"

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO courses (course_code, course_name, total_sessions, allowed_absences)
            VALUES (?, ?, ?, ?)
            """,
            (course_code, course_name, total_sessions, allowed_absences),
        )
        conn.commit()
        return True, "Ders başarıyla eklendi."
    except sqlite3.IntegrityError:
        return False, "Bu ders kodu zaten kayıtlı!"
    finally:
        conn.close()


def get_all_courses(search_text=""):
    conn = get_connection()
    cursor = conn.cursor()

    if search_text:
        query = """
            SELECT id, course_code, course_name, total_sessions, allowed_absences
            FROM courses 
            WHERE course_code LIKE ? OR course_name LIKE ?
            ORDER BY id DESC
        """
        pattern = f"%{search_text}%"
        cursor.execute(query, (pattern, pattern))
    else:
        cursor.execute(
            """
            SELECT id, course_code, course_name, total_sessions, allowed_absences
            FROM courses
            ORDER BY id DESC
            """
        )

    rows = cursor.fetchall()
    conn.close()
    return rows


# Function to update an existing course
def update_course(course_id, course_code, course_name, total_sessions, allowed_absences):
    if allowed_absences > total_sessions:
        return False, "Devamsızlık hakkı toplam oturum sayısından fazla olamaz!"

    # Open database connection
    conn = get_connection()
    # Create cursor
    cursor = conn.cursor()
    try:
        # Update course details for the given course_id
        cursor.execute(
            """
            UPDATE courses 
            SET course_code = ?, course_name = ?, total_sessions = ?, allowed_absences = ?
            WHERE id = ?
            """,
            (course_code, course_name, total_sessions, allowed_absences, course_id),
        )
        conn.commit()
        return True, "Ders bilgileri güncellendi."
    except sqlite3.IntegrityError:
        # Handle duplicate course_code error
        return False, "Bu ders kodu başka bir derse ait!"
    finally:
        # Always close connection
        conn.close()


# Function to delete a course by its ID
def delete_course(course_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    conn.commit()
    conn.close()
    return True, "Ders silindi."