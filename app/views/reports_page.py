from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QShowEvent
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from database.attendance_repo import get_attendance_summary
from database.course_repo import get_all_courses
from database.student_repo import get_all_students


class ReportsPage(QWidget):
    """Attendance analytics page showing per-student/course attendance rates and risk status."""

    def __init__(self) -> None:
        super().__init__()
        main_layout = QVBoxLayout(self)

        title_label = QLabel("Devam Durumu Raporları")
        title_label.setObjectName("page_title")
        main_layout.addWidget(title_label)

        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(12)
        self.combo_student = QComboBox()
        self.combo_student.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.combo_student.setMinimumContentsLength(18)
        self.combo_course = QComboBox()
        self.combo_course.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.combo_course.setMinimumContentsLength(18)
        self.btn_reset = QPushButton("Filtreyi Sıfırla")
        self.btn_reset.setMinimumHeight(58)

        self.combo_student.currentIndexChanged.connect(self.load_report)
        self.combo_course.currentIndexChanged.connect(self.load_report)
        self.btn_reset.clicked.connect(self.reset_filters)

        filter_layout.addWidget(self._create_filter_box("Öğrenci Filtresi", self.combo_student), 2)
        filter_layout.addWidget(self._create_filter_box("Ders Filtresi", self.combo_course), 2)
        filter_layout.addWidget(self.btn_reset)
        main_layout.addLayout(filter_layout)

        self.table = QTableWidget()
        self.table.verticalHeader().setVisible(False)
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels(
            [
                "Öğrenci No",
                "Ad Soyad",
                "Ders",
                "Oturum",
                "Katılım",
                "Devamsızlık",
                "Hak",
                "Devam Oranı",
                "Durum",
            ]
        )
        header = self.table.horizontalHeader()
        for col in (0, 3, 4, 5, 6, 8):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Interactive)
        self.table.setColumnWidth(1, 140)
        self.table.setColumnWidth(7, 125)
        self.table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setDefaultSectionSize(38)
        self.table.setAlternatingRowColors(True)

        main_layout.addWidget(self.table)

        self.load_filters()
        self.load_report()

    def _create_filter_box(self, label_text: str, widget: QWidget) -> QFrame:
        """Wrap a filter control inside a labeled card matching the attendance page."""
        box = QFrame()
        box.setObjectName("field_card")
        layout = QVBoxLayout(box)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        lbl = QLabel(label_text)
        lbl.setObjectName("field_label")
        layout.addWidget(lbl)
        layout.addWidget(widget)
        return box

    def showEvent(self, event: QShowEvent) -> None:
        """Reload filter options and report rows when the page becomes visible."""
        super().showEvent(event)
        self.load_filters()
        self.load_report()

    def load_filters(self) -> None:
        """Populate student and course filter dropdowns while preserving active selections."""
        current_student_id = self.combo_student.currentData()
        current_course_id = self.combo_course.currentData()

        self.combo_student.blockSignals(True)
        self.combo_student.clear()
        self.combo_student.addItem("Tüm Öğrenciler", None)
        for s in get_all_students():
            self.combo_student.addItem(f"{s[1]} - {s[2]} {s[3]}", s[0])
        if current_student_id is not None:
            idx = self.combo_student.findData(current_student_id)
            if idx != -1:
                self.combo_student.setCurrentIndex(idx)
        self.combo_student.blockSignals(False)

        self.combo_course.blockSignals(True)
        self.combo_course.clear()
        self.combo_course.addItem("Tüm Dersler", None)
        for c in get_all_courses():
            self.combo_course.addItem(f"{c[1]} - {c[2]}", c[0])
        if current_course_id is not None:
            idx = self.combo_course.findData(current_course_id)
            if idx != -1:
                self.combo_course.setCurrentIndex(idx)
        self.combo_course.blockSignals(False)

    def load_report(self) -> None:
        """Query aggregated attendance stats and render progress bars and status badges."""
        selected_student_id = self.combo_student.currentData()
        selected_course_id = self.combo_course.currentData()

        records = get_attendance_summary(selected_student_id, selected_course_id)
        self.table.setRowCount(len(records))

        for row_idx, row in enumerate(records):
            (
                student_no,
                full_name,
                course_info,
                total_sessions,
                present,
                absent,
                allowed_absences,
            ) = row

            recorded_sessions = present + absent
            percentage = (
                round((present / recorded_sessions) * 100, 1) if recorded_sessions > 0 else 0.0
            )
            status_text = (
                "İyi Durumda" if absent <= allowed_absences else "Devamsızlıktan Kaldı"
            )

            values = [
                student_no,
                full_name,
                course_info,
                total_sessions,
                present,
                absent,
                allowed_absences,
            ]
            for col_idx, val in enumerate(values):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row_idx, col_idx, item)

            progress = QProgressBar()
            progress.setRange(0, 100)
            progress.setValue(round(percentage))
            progress.setFormat(f"%{percentage}")
            self.table.setCellWidget(row_idx, 7, progress)

            if absent <= allowed_absences:
                bg_color = QColor("#dcfce7")
                text_color = QColor("#166534")
            else:
                bg_color = QColor("#fee2e2")
                text_color = QColor("#991b1b")

            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            status_item.setBackground(bg_color)
            status_item.setForeground(text_color)
            self.table.setItem(row_idx, 8, status_item)

    def reset_filters(self) -> None:
        """Clear both student and course filters to show all records."""
        self.combo_student.setCurrentIndex(0)
        self.combo_course.setCurrentIndex(0)
