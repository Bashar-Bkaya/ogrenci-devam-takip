import os
import sys
import sqlite3

# Check if the app is running as a standalone exe
if getattr(sys, "frozen", False):
    # Set base directory to the folder containing the exe file
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Set base directory to the main project root during normal execution
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Define the database file path inside the 'data' folder
DB_PATH = os.path.join(BASE_DIR, "data", "attendance.db")


# Function to create and return a database connection
def get_connection():
    # Create the 'data' folder if it does not already exist
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    # Connect to the SQLite database file (creates it if missing)
    conn = sqlite3.connect(DB_PATH)
    # Enable Foreign Key constraints in SQLite (disabled by default)
    conn.execute("PRAGMA foreign_keys = ON;")
    # Return the active connection object
    return conn


# Function to create the 3 required tables if they don't exist
def init_db():
    # Open a connection to the database
    conn = get_connection()
    # Create a cursor object to execute SQL commands
    cursor = conn.cursor()

    # create 'students' table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_no TEXT NOT NULL UNIQUE,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # create 'courses' table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_code TEXT NOT NULL UNIQUE,
            course_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # create 'attendance' table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
            UNIQUE(student_id, course_id, attendance_date)
        );
    """)

    conn.commit()
    conn.close()