import sqlite3
# Import get_connection function
from database.connection import get_connection


# Function to insert a new course into the database
def add_course(course_code, course_name):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO courses (course_code, course_name) VALUES (?, ?)",
            (course_code, course_name),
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
            SELECT id, course_code, course_name 
            FROM courses 
            WHERE course_code LIKE ? OR course_name LIKE ?
            ORDER BY id DESC
        """
        pattern = f"%{search_text}%"
        cursor.execute(query, (pattern, pattern))
    else:
        cursor.execute("SELECT id, course_code, course_name FROM courses ORDER BY id DESC")

    rows = cursor.fetchall()
    conn.close()
    return rows


# Function to update an existing course
def update_course(course_id, course_code, course_name):
    # Open database connection
    conn = get_connection()
    # Create cursor
    cursor = conn.cursor()
    try:
        # Update course details for the given course_id
        cursor.execute(
            """
            UPDATE courses 
            SET course_code = ?, course_name = ? 
            WHERE id = ?
            """,
            (course_code, course_name, course_id),
        )
        # Save changes
        conn.commit()
        # Return success status and message
        return True, "Ders bilgileri güncellendi."
    except sqlite3.IntegrityError:
        # Handle duplicate course_code error
        return False, "Bu ders kodu başka bir derse ait!"
    finally:
        # Always close connection
        conn.close()


# Function to delete a course by its ID
def delete_course(course_id):
    # Open database connection
    conn = get_connection()
    # Create cursor
    cursor = conn.cursor()
    # Delete the course row with the matching ID
    cursor.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    # Save changes
    conn.commit()
    # Close connection
    conn.close()
    # Return success status and message
    return True, "Ders silindi."