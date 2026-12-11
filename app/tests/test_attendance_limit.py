import os
import sqlite3
import tempfile
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication

from database import connection
from database.attendance_repo import add_attendance
from database.course_repo import get_all_courses
from database.student_repo import add_student, get_all_students
from views.reports_page import ReportsPage


class AttendanceLimitTest(unittest.TestCase):
    """Tests for legacy schema migration and absence limit status evaluation."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self) -> None:
        self.original_db_path = connection.DB_PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.addCleanup(setattr, connection, "DB_PATH", self.original_db_path)
        connection.DB_PATH = os.path.join(self.temp_dir.name, "attendance.db")

        db = sqlite3.connect(connection.DB_PATH)
        db.execute("""
            CREATE TABLE courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT NOT NULL UNIQUE,
                course_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute(
            "INSERT INTO courses (course_code, course_name) VALUES (?, ?)",
            ("OLD101", "Old Course"),
        )
        db.commit()
        db.close()
        connection.init_db()

    def test_existing_courses_get_default_absence_limits(self) -> None:
        course = get_all_courses()[0]
        self.assertEqual(course[3:], (14, 3))

    def test_report_only_marks_student_over_the_absence_limit(self) -> None:
        self.assertEqual(self._report_status_for_absences(3), "İyi Durumda")
        self.assertEqual(
            self._report_status_for_absences(4),
            "Devamsızlıktan Kaldı",
        )

    def _report_status_for_absences(self, absence_count: int) -> str:
        add_student(f"1234567{absence_count}", "Test", "Student")
        student_id = get_all_students()[0][0]
        course_id = get_all_courses()[0][0]

        for day in range(1, absence_count + 1):
            success, message = add_attendance(
                student_id,
                course_id,
                f"2026-01-{day:02d}",
                "Absent",
            )
            self.assertTrue(success, message)

        report = ReportsPage()
        report.combo_student.setCurrentIndex(report.combo_student.findData(student_id))
        report.load_report()
        status = report.table.item(0, 8).text()
        report.close()
        return status
