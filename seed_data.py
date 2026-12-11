import os
import random
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app"))

from database.attendance_repo import add_attendance
from database.connection import init_db
from database.course_repo import add_course, get_all_courses
from database.student_repo import add_student, get_all_students


def seed_database() -> None:
    """Populate the SQLite database with deterministic sample courses, students, and attendance."""
    init_db()

    courses = [
        ("YZM-74410", "Yapay Zeka Ajanları ve Çok Modlu Sistemler"),
        ("YZM-74415", "Veri Bilimi İçin Python İle Programlama"),
        ("YZM-74401", "Kriptografi Teori ve Uygulamaları"),
        ("LEE460017", "Bilimsel Araştırma Yöntemleri ve Etik"),
        ("LEE460031", "Tez Hazırlık"),
        ("YZM-74419", "Siber Güvenlik Temelleri ve Uygulamaları"),
        ("YZM-74403", "Bilgisayarla Görü"),
        ("YZM-44051", "Doğal Dil İşleme"),
        ("YZM-74406", "Yapay Zeka Etiği ve Açıklanabilirlik"),
        ("YZM-44003", "Derin Öğrenme"),
        ("YZM-74441", "Sektörel Yapay Zeka Uygulamaları"),
        ("YZM-74430", "Robot İşletim Sistemi"),
        ("YZM-44001", "Makine Öğrenmesi"),
        ("YZM-44036", "Kuantum Bilgisayar Sistemleri"),
        ("YZM-44011", "İleri Görüntü ve Video İşleme"),
        ("YZM-44039", "Veri Madenciliği"),
    ]

    added_courses = sum(1 for code, name in courses if add_course(code, name, 14, 3)[0])

    students = [
        ("20261001", "Burak", "Yıldız"),
        ("20261002", "Elif", "Korkmaz"),
        ("20261003", "Kerem", "Aydın"),
        ("20261004", "Selin", "Öztürk"),
        ("20261005", "Can", "Arslan"),
        ("20261006", "Merve", "Koç"),
        ("20261007", "Emre", "Aksoy"),
        ("20261008", "Deniz", "Yalçın"),
        ("20261009", "Zeynep", "Çelik"),
        ("20261010", "Mert", "Şahin"),
        ("20261011", "Ece", "Polat"),
        ("20261012", "Kaan", "Erdoğan"),
        ("20261013", "İrem", "Yılmaz"),
        ("20261014", "Onur", "Demir"),
        ("20261015", "Melis", "Kaya"),
        ("20261016", "Tolga", "Güneş"),
        ("20261017", "Ceren", "Bozkurt"),
        ("20261018", "Arda", "Karaca"),
        ("20261019", "Buse", "Özkan"),
        ("20261020", "Serkan", "Tekin"),
    ]

    added_students = sum(1 for no, first, last in students if add_student(no, first, last)[0])

    all_students = get_all_students()
    all_courses = get_all_courses()
    if not all_students or not all_courses:
        return

    student_map = {s[1]: s[0] for s in all_students}
    course_map = {c[1]: c[0] for c in all_courses}

    enrollments = {
        "YZM-44001": ["20261001", "20261002", "20261003", "20261004", "20261005", "20261006", "20261007"],
        "YZM-44003": ["20261001", "20261003", "20261008", "20261009", "20261010", "20261011"],
        "YZM-44051": ["20261002", "20261004", "20261012", "20261013", "20261014", "20261015"],
        "YZM-74415": ["20261005", "20261009", "20261016", "20261017", "20261018", "20261019", "20261020"],
        "YZM-74419": ["20261006", "20261010", "20261012", "20261016", "20261019"],
        "YZM-44039": ["20261007", "20261008", "20261011", "20261014", "20261017", "20261020"],
    }

    random.seed(42)

    dates_by_course = {
        "YZM-44001": ["2026-10-19", "2026-10-26", "2026-11-02", "2026-11-09", "2026-11-16"],
        "YZM-44003": ["2026-10-20", "2026-10-27", "2026-11-03", "2026-11-10", "2026-11-17"],
        "YZM-44051": ["2026-10-21", "2026-10-28", "2026-11-04"],
        "YZM-74415": ["2026-10-22", "2026-11-05", "2026-11-12", "2026-11-19"],
        "YZM-74419": ["2026-10-23", "2026-11-06", "2026-11-13", "2026-11-20"],
        "YZM-44039": ["2026-10-29", "2026-11-12"],
    }

    high_absence_students = {"20261003", "20261010", "20261016", "20261019"}

    added_attendance = 0
    for course_code, student_nos in enrollments.items():
        course_id = course_map[course_code]
        for date_str in dates_by_course[course_code]:
            for student_no in student_nos:
                student_id = student_map[student_no]
                present_prob = 0.30 if student_no in high_absence_students else 0.85
                status = "Present" if random.random() < present_prob else "Absent"

                if add_attendance(student_id, course_id, date_str, status)[0]:
                    added_attendance += 1

    print(
        f"Başarıyla eklendi: {added_courses} Ders, {added_students} Öğrenci, "
        f"{added_attendance} Yoklama Kaydı!"
    )


if __name__ == "__main__":
    seed_database()
