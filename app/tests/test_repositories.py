import os
import tempfile
import unittest

from database import connection
from database.attendance_repo import (
    add_attendance,
    delete_attendance,
    get_all_attendance,
    get_attendance_summary,
    get_dashboard_stats,
    get_enrolled_student_ids,
    get_recent_attendance,
    get_recorded_student_ids_for_date,
)
from database.course_repo import add_course, delete_course, get_all_courses, update_course
from database.student_repo import (
    add_student,
    delete_student,
    get_all_students,
    update_student,
)


class RepositoriesTest(unittest.TestCase):
    """Integration tests for student, course, and attendance SQLite repositories."""

    def setUp(self) -> None:
        self.original_db_path = connection.DB_PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.addCleanup(setattr, connection, "DB_PATH", self.original_db_path)
        connection.DB_PATH = os.path.join(self.temp_dir.name, "test_attendance.db")
        connection.init_db()

    def test_student_crud_and_search(self) -> None:
        ok, _ = add_student("20260001", "Elif", "Korkmaz")
        self.assertTrue(ok)
        self.assertFalse(add_student("20260001", "Duplicate", "Student")[0])

        students = get_all_students()
        self.assertEqual(len(students), 1)
        student_id = students[0][0]

        self.assertEqual(len(get_all_students("Elif")), 1)
        self.assertEqual(len(get_all_students("Nonexistent")), 0)

        ok, _ = update_student(student_id, "20260002", "Elif", "Yılmaz")
        self.assertTrue(ok)
        self.assertEqual(get_all_students()[0][1:], ("20260002", "Elif", "Yılmaz"))

        delete_student(student_id)
        self.assertEqual(get_all_students(), [])

    def test_course_crud_and_limits_validation(self) -> None:
        self.assertFalse(add_course("CS101", "Intro", 10, 11)[0])
        self.assertFalse(add_course("CS101", "Intro", 0, 0)[0])
        self.assertFalse(add_course("CS101", "Intro", 10, -1)[0])

        ok, _ = add_course("CS101", "Algorithms", 14, 3)
        self.assertTrue(ok)
        self.assertFalse(add_course("CS101", "Duplicate", 14, 3)[0])

        course_id = get_all_courses("Algo")[0][0]
        self.assertFalse(update_course(course_id, "CS101", "Algorithms", 5, 6)[0])
        self.assertTrue(update_course(course_id, "CS102", "Data Structures", 12, 2)[0])
        self.assertEqual(get_all_courses()[0][1:], ("CS102", "Data Structures", 12, 2))

        delete_course(course_id)
        self.assertEqual(get_all_courses(), [])

    def test_attendance_lifecycle_stats_and_cascade(self) -> None:
        add_student("20260001", "Burak", "Yıldız")
        add_student("20260002", "Selin", "Öztürk")
        add_course("YZM101", "Machine Learning", 14, 3)

        students = get_all_students()
        s1_id = next(s[0] for s in students if s[1] == "20260001")
        s2_id = next(s[0] for s in students if s[1] == "20260002")
        course_id = get_all_courses()[0][0]

        self.assertFalse(add_attendance(s1_id, course_id, "2026-10-01", "Late")[0])
        self.assertTrue(add_attendance(s1_id, course_id, "2026-10-01", "Present")[0])
        self.assertFalse(add_attendance(s1_id, course_id, "2026-10-01", "Absent")[0])
        self.assertTrue(add_attendance(s2_id, course_id, "2026-10-01", "Absent")[0])
        self.assertTrue(add_attendance(s1_id, course_id, "2026-10-08", "Present")[0])

        self.assertEqual(len(get_all_attendance()), 3)
        self.assertEqual(len(get_recent_attendance(2)), 2)
        self.assertEqual(get_enrolled_student_ids(course_id), {s1_id, s2_id})
        self.assertEqual(
            get_recorded_student_ids_for_date(course_id, "2026-10-01"), {s1_id, s2_id}
        )

        total_students, total_courses, total_sessions, rate = get_dashboard_stats()
        self.assertEqual((total_students, total_courses, total_sessions), (2, 1, 2))
        self.assertAlmostEqual(rate, 66.7, places=1)

        summary = get_attendance_summary(student_id=s1_id, course_id=course_id)
        self.assertEqual(len(summary), 1)
        self.assertEqual(summary[0][4:6], (2, 0))

        first_record_id = get_all_attendance()[0][0]
        delete_attendance(first_record_id)
        self.assertEqual(len(get_all_attendance()), 2)

        delete_course(course_id)
        self.assertEqual(get_all_attendance(), [])
