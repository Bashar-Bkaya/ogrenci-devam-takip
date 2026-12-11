import unittest

from validators import (
    validate_course_code,
    validate_course_name,
    validate_person_name,
    validate_student_no,
)


class ValidatorsTest(unittest.TestCase):
    """Unit tests for input validation and Turkish text normalization."""

    def test_validate_student_no(self) -> None:
        self.assertEqual(validate_student_no(" 20261001 "), (True, "20261001"))
        self.assertFalse(validate_student_no("")[0])
        self.assertFalse(validate_student_no("123")[0])
        self.assertFalse(validate_student_no("1234567890123456")[0])
        self.assertFalse(validate_student_no("2026A001")[0])

    def test_validate_person_name_normalizes_turkish_characters(self) -> None:
        self.assertEqual(validate_person_name("  irem  yılmaz "), (True, "İrem Yılmaz"))
        self.assertEqual(validate_person_name("ırmak İSMAİL"), (True, "Irmak İsmail"))
        self.assertEqual(validate_person_name("çağlar öztürk"), (True, "Çağlar Öztürk"))
        self.assertFalse(validate_person_name("")[0])
        self.assertFalse(validate_person_name("A")[0])
        self.assertFalse(validate_person_name("Ali123")[0])
        self.assertFalse(validate_person_name("Ali's")[0])

    def test_validate_course_code(self) -> None:
        self.assertEqual(validate_course_code(" yzm-44001 "), (True, "YZM-44001"))
        self.assertFalse(validate_course_code("")[0])
        self.assertFalse(validate_course_code("A")[0])
        self.assertFalse(validate_course_code("YZM 101")[0])
        self.assertFalse(validate_course_code("A" * 16)[0])

    def test_validate_course_name(self) -> None:
        self.assertEqual(
            validate_course_name("  Derin Öğrenme (AI & ML) - 101 "),
            (True, "Derin Öğrenme (AI & ML) - 101"),
        )
        self.assertFalse(validate_course_name("")[0])
        self.assertFalse(validate_course_name("AI")[0])
        self.assertFalse(validate_course_name("Course; DROP TABLE")[0])
