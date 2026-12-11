from typing import Optional
from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QColor, QFont, QMouseEvent, QShowEvent
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from database.attendance_repo import (
    add_attendance,
    delete_attendance,
    get_all_attendance,
    get_enrolled_student_ids,
    get_recorded_student_ids_for_date,
)
from database.course_repo import get_all_courses
from database.student_repo import get_all_students


class AttendancePage(QWidget):
    """Attendance entry and history page with smart course-based student prioritization."""

    def __init__(self) -> None:
        super().__init__()
        self.selected_attendance_id: Optional[int] = None

        main_layout = QVBoxLayout(self)

        title_label = QLabel("Yoklama İşlemleri")
        title_label.setObjectName("page_title")
        main_layout.addWidget(title_label)

        self.combo_course = QComboBox()
        self.combo_course.setMaxVisibleItems(8)
        self.combo_course.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.combo_course.setMinimumContentsLength(18)
        self.combo_course.currentIndexChanged.connect(self.filter_students_by_course)

        self.combo_student = QComboBox()
        self.combo_student.setMaxVisibleItems(8)
        self.combo_student.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.combo_student.setMinimumContentsLength(18)

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setMaximumDate(QDate.currentDate())
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        self.date_input.dateChanged.connect(self.filter_students_by_course)

        self.combo_status = QComboBox()
        self.combo_status.addItem("-- Durum Seçiniz --", None)
        self.combo_status.addItem("Var (Katıldı)", "Present")
        self.combo_status.addItem("Yok (Katılmadı)", "Absent")

        form_layout = QHBoxLayout()
        form_layout.setSpacing(12)

        form_layout.addWidget(self.create_field_box("1. Ders Seçin", self.combo_course), 2)
        form_layout.addWidget(self.create_field_box("2. Öğrenci Seçin", self.combo_student), 2)
        form_layout.addWidget(self.create_field_box("3. Yoklama Tarihi", self.date_input), 1)
        form_layout.addWidget(self.create_field_box("4. Katılım Durumu", self.combo_status), 1)

        self.btn_save = QPushButton("Yoklamayı Kaydet")
        self.btn_save.setMinimumHeight(58)
        self.btn_save.setProperty("btnType", "add")
        self.btn_save.clicked.connect(self.handle_save)
        form_layout.addWidget(self.btn_save)

        main_layout.addLayout(form_layout)

        action_layout = QHBoxLayout()
        self.btn_delete = QPushButton("Seçili Kaydı Sil")
        self.btn_delete.setProperty("btnType", "delete")
        self.btn_delete.clicked.connect(self.handle_delete)
        action_layout.addWidget(self.btn_delete)
        action_layout.addStretch()

        self.count_label = QLabel("Toplam Kayıt: 0")
        self.count_label.setObjectName("meta_label")
        action_layout.addWidget(self.count_label)
        main_layout.addLayout(action_layout)

        self.table = QTableWidget()
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(38)
        self.table.setAlternatingRowColors(True)
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Öğrenci No", "Ad Soyad", "Ders", "Tarih", "Durum"]
        )
        self.table.setColumnHidden(0, True)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Interactive)
        self.table.setColumnWidth(1, 120)
        self.table.setColumnWidth(2, 165)
        self.table.setColumnWidth(4, 115)
        self.table.setColumnWidth(5, 145)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.cellClicked.connect(self.on_row_selected)
        main_layout.addWidget(self.table)

        self.load_dropdowns()
        self.load_attendance()

    def create_field_box(self, label_text: str, widget: QWidget) -> QFrame:
        """Wrap a form input widget inside a labeled card container."""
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
        """Refresh maximum allowed date, dropdowns, and records when the page opens."""
        super().showEvent(event)
        self.date_input.setMaximumDate(QDate.currentDate())
        self.load_dropdowns()
        self.load_attendance()

    def load_dropdowns(self) -> None:
        """Reload course dropdown while preserving the active selection."""
        current_course_id = self.combo_course.currentData()

        self.combo_course.blockSignals(True)
        self.combo_course.clear()
        self.combo_course.addItem("-- Ders Seçiniz --", None)
        for course in get_all_courses():
            self.combo_course.addItem(f"{course[1]} - {course[2]}", course[0])

        if current_course_id is not None:
            idx = self.combo_course.findData(current_course_id)
            if idx != -1:
                self.combo_course.setCurrentIndex(idx)
        self.combo_course.blockSignals(False)

        self.filter_students_by_course()

    def filter_students_by_course(self) -> None:
        """Prioritize previously enrolled students in bold and mark entries already recorded today."""
        course_id = self.combo_course.currentData()
        attendance_date = self.date_input.date().toString("yyyy-MM-dd")

        self.combo_student.clear()
        self.combo_student.addItem("-- Öğrenci Seçiniz --", None)

        all_students = get_all_students()
        if not all_students:
            return

        if course_id is None:
            for s in all_students:
                self.combo_student.addItem(f"{s[2]} {s[3]} ({s[1]})", s[0])
            return

        bold_font = QFont()
        bold_font.setBold(True)

        enrolled_ids = get_enrolled_student_ids(course_id)
        recorded_today_ids = get_recorded_student_ids_for_date(course_id, attendance_date)

        enrolled_students = [s for s in all_students if s[0] in enrolled_ids]
        other_students = [s for s in all_students if s[0] not in enrolled_ids]

        for s in enrolled_students:
            check_mark = " ✓" if s[0] in recorded_today_ids else ""
            self.combo_student.addItem(f"{s[2]} {s[3]} ({s[1]}){check_mark}", s[0])
            idx = self.combo_student.count() - 1
            self.combo_student.setItemData(idx, bold_font, Qt.ItemDataRole.FontRole)

        for s in other_students:
            self.combo_student.addItem(f"{s[2]} {s[3]} ({s[1]})", s[0])

    def load_attendance(self) -> None:
        """Fetch and display all attendance records in the history table."""
        records = get_all_attendance()
        self.table.setRowCount(len(records))
        self.count_label.setText(f"Toplam Kayıt: {len(records)}")

        for row_idx, record in enumerate(records):
            for col_idx, value in enumerate(record):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                if col_idx == 5:
                    if value == "Present":
                        item.setText("Var (Katıldı)")
                        item.setBackground(QColor("#dcfce7"))
                        item.setForeground(QColor("#166534"))
                    else:
                        item.setText("Yok (Katılmadı)")
                        item.setBackground(QColor("#fee2e2"))
                        item.setForeground(QColor("#991b1b"))

                self.table.setItem(row_idx, col_idx, item)

    def on_row_selected(self, row: int, column: int) -> None:
        """Store the selected attendance record ID when a table row is clicked."""
        self.selected_attendance_id = int(self.table.item(row, 0).text())

    def handle_save(self) -> None:
        """Validate selections, request confirmation, and save a new attendance entry."""
        course_id = self.combo_course.currentData()
        student_id = self.combo_student.currentData()
        status = self.combo_status.currentData()

        if course_id is None or student_id is None or status is None:
            QMessageBox.warning(
                self, "Uyarı", "Lütfen ders, öğrenci ve katılım durumunu seçiniz!"
            )
            return

        selected_date = self.date_input.date()
        if selected_date > QDate.currentDate():
            QMessageBox.warning(
                self, "Uyarı", "İleri bir tarih için yoklama kaydı oluşturulamaz!"
            )
            return

        attendance_date = selected_date.toString("yyyy-MM-dd")
        course_text = self.combo_course.currentText()
        student_text = self.combo_student.currentText()
        status_text = self.combo_status.currentText()

        reply = QMessageBox.question(
            self,
            "Yoklama Onayı",
            f"Ders: {course_text}\nÖğrenci: {student_text}\nTarih: {attendance_date}\n"
            f"Durum: {status_text}\n\nKaydetmek istiyor musunuz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        success, message = add_attendance(student_id, course_id, attendance_date, status)
        if success:
            self.selected_attendance_id = None
            self.combo_student.setCurrentIndex(0)
            self.combo_status.setCurrentIndex(0)
            self.filter_students_by_course()
            self.load_attendance()
        else:
            QMessageBox.warning(self, "Hata", message)

    def handle_delete(self) -> None:
        """Prompt for confirmation and delete the selected attendance entry."""
        if self.selected_attendance_id is None:
            QMessageBox.warning(
                self, "Uyarı", "Lütfen silmek için tablodan bir kayıt seçiniz!"
            )
            return

        reply = QMessageBox.question(
            self,
            "Onay",
            "Seçili yoklama kaydını silmek istediğinize emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            delete_attendance(self.selected_attendance_id)
            self.selected_attendance_id = None
            self.filter_students_by_course()
            self.load_attendance()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Clear table selection when clicking outside table rows."""
        self.table.clearSelection()
        self.selected_attendance_id = None
        super().mousePressEvent(event)
