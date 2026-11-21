import sqlite3
from database.connection import get_connection


def add_student(student_no, first_name, last_name):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO students (student_no, first_name, last_name) VALUES (?, ?, ?)",
            (student_no, first_name, last_name),
        )
        conn.commit()
        return True, "Öğrenci başarıyla eklendi."
    except sqlite3.IntegrityError:
        return False, "Bu öğrenci numarası zaten kayıtlı!"
    finally:
        conn.close()


# Function to fetch all students or filter them by search text
def get_all_students(search_text=""):
    # Open database connection
    conn = get_connection()
    # Create cursor
    cursor = conn.cursor()
    # Check if the user typed something in the search bar
    if search_text:
        # SQL query to search across student_no, first_name, and last_name
        query = """
            SELECT id, student_no, first_name, last_name 
            FROM students 
            WHERE student_no LIKE ? OR first_name LIKE ? OR last_name LIKE ?
            ORDER BY id DESC
        """
        # Add '%' wildcards before and after search text for partial matching
        pattern = f"%{search_text}%"
        # Execute the search query with the 3 parameters
        cursor.execute(query, (pattern, pattern, pattern))
    else:
        # If search bar is empty, fetch all students ordered by newest first
        cursor.execute("SELECT id, student_no, first_name, last_name FROM students ORDER BY id DESC")

    # Fetch all matching rows as a list of tuples
    rows = cursor.fetchall()
    # Close connection
    conn.close()
    # Return the list of students
    return rows


# Function to update an existing student's information
def update_student(student_id, student_no, first_name, last_name):
    # Open database connection
    conn = get_connection()
    # Create cursor
    cursor = conn.cursor()
    try:
        # Update the student record matching the given student_id
        cursor.execute(
            """
            UPDATE students 
            SET student_no = ?, first_name = ?, last_name = ? 
            WHERE id = ?
            """,
            (student_no, first_name, last_name, student_id),
        )
        # Save changes
        conn.commit()
        # Return success status and message
        return True, "Öğrenci bilgileri güncellendi."
    except sqlite3.IntegrityError:
        # Handle error if the new student_no already belongs to another student
        return False, "Bu öğrenci numarası başka bir öğrenciye ait!"
    finally:
        # Always close connection
        conn.close()


# Function to delete a student by their ID
def delete_student(student_id):
    # Open database connection
    conn = get_connection()
    # Create cursor
    cursor = conn.cursor()
    # Delete the student row with the matching ID
    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    # Save changes
    conn.commit()
    # Close connection
    conn.close()
    # Return success status and message
    return True, "Öğrenci silindi."