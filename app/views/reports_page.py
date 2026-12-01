from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QProgressBar,
)

from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt

from database.student_repo import get_all_students
from database.course_repo import get_all_courses
from database.attendance_repo import get_attendance_summary

class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Raporlar")
        main_layout = QVBoxLayout(self)

        title_label = QLabel("Devam Durumu Raporları")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        main_layout.addWidget(title_label)

        # Filters Layout
        filter_layout = QHBoxLayout()
        self.combo_student = QComboBox()
        self.combo_course = QComboBox()
        self.btn_reset = QPushButton("Filtreyi Sıfırla")

        self.combo_student.currentIndexChanged.connect(self.load_report)
        self.combo_course.currentIndexChanged.connect(self.load_report)
        self.btn_reset.clicked.connect(self.reset_filters)

        filter_layout.addWidget(QLabel("Öğrenci:"))
        filter_layout.addWidget(self.combo_student)
        filter_layout.addWidget(QLabel("Ders:"))
        filter_layout.addWidget(self.combo_course)
        filter_layout.addWidget(self.btn_reset)
        main_layout.addLayout(filter_layout)

        self.table = QTableWidget()
        self.table.verticalHeader().setVisible(False)
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Öğrenci No",
            "Ad Soyad",
            "Ders",
            "Planlanan Oturum",
            "Katılım (Present)",
            "Devamsızlık (Absent)",
            "Devamsızlık Hakkı",
            "Devam Oranı (%)",
            "Durum",
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.table.verticalHeader().setDefaultSectionSize(38)
        # تفعيل تلوين الصفوف بالتناوب لتسهيل القراءة
        self.table.setAlternatingRowColors(True)
        
        main_layout.addWidget(self.table)

        self.load_filters()
        self.load_report()

    def showEvent(self, event):
        super().showEvent(event)
        self.load_filters()
        self.load_report()

    def load_filters(self):
        # Block signals temporarily while clearing/reloading so update_table isn't triggered repeatedly
        self.combo_student.blockSignals(True)
        self.combo_student.clear()
        self.combo_student.addItem("Tüm Öğrenciler", None)
        for s in get_all_students():
            self.combo_student.addItem(f"{s[1]} - {s[2]} {s[3]}", s[0])
        self.combo_student.blockSignals(False)

        self.combo_course.blockSignals(True)
        self.combo_course.clear()
        self.combo_course.addItem("Tüm Dersler", None)
        for c in get_all_courses():
            self.combo_course.addItem(f"{c[1]} - {c[2]}", c[0])
        self.combo_course.blockSignals(False)

    def load_report(self):
        selected_student_id = self.combo_student.currentData()
        selected_course_id = self.combo_course.currentData()

        records = get_attendance_summary(selected_student_id, selected_course_id)
        self.table.setRowCount(len(records))

        for row_idx, row in enumerate(records):
            student_no, full_name, course_info, total_sessions, present, absent, allowed_absences = row

            recorded_sessions = present + absent
            percentage = round((present / recorded_sessions) * 100, 1) if recorded_sessions > 0 else 0
            status_text = "İyi Durumda" if absent <= allowed_absences else "Devamsızlıktan Kaldı"

            self.table.setItem(row_idx, 0, QTableWidgetItem(str(student_no)))
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(full_name)))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(course_info)))
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(total_sessions)))
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(present)))
            self.table.setItem(row_idx, 5, QTableWidgetItem(str(absent)))
            self.table.setItem(row_idx, 6, QTableWidgetItem(str(allowed_absences)))

            progress = QProgressBar()
            progress.setRange(0, 100)
            progress.setValue(round(percentage))
            progress.setFormat(f"%{percentage}")

            self.table.setCellWidget(row_idx, 7, progress)

            if absent <= allowed_absences:
                bg_color = QColor("#ccffcc")
                text_color = QColor("#145a32")
            else:
                bg_color = QColor("#ffcccc")
                text_color = QColor("#78281f")

            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            status_item.setBackground(bg_color)
            status_item.setForeground(text_color)
            self.table.setItem(row_idx, 8, status_item)

    def reset_filters(self):
        self.combo_student.setCurrentIndex(0)
        self.combo_course.setCurrentIndex(0)