from typing import Optional
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from database.course_repo import (
    add_course,
    delete_course,
    get_all_courses,
    update_course,
)
from validators import validate_course_code, validate_course_name


class CoursesPage(QWidget):
    """CRUD management page for courses, total session counts, and absence limits."""

    def __init__(self) -> None:
        super().__init__()
        self.selected_course_id: Optional[int] = None

        main_layout = QVBoxLayout(self)

        title_label = QLabel("Ders Yönetimi")
        title_label.setObjectName("page_title")
        main_layout.addWidget(title_label)

        self.course_count_label = QLabel("Toplam Ders: 0")
        self.course_count_label.setObjectName("meta_label")
        main_layout.addWidget(self.course_count_label)

        form_layout = QHBoxLayout()
        self.input_course_code = QLineEdit()
        self.input_course_code.setPlaceholderText("Ders Kodu (örn: BSM101)")

        self.input_course_name = QLineEdit()
        self.input_course_name.setPlaceholderText("Ders Adı")

        self.input_total_sessions = QSpinBox()
        self.input_total_sessions.setRange(1, 9999)
        self.input_total_sessions.setValue(14)
        self.input_total_sessions.setPrefix("Oturum: ")
        self.input_total_sessions.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.input_allowed_absences = QSpinBox()
        self.input_allowed_absences.setRange(0, 9999)
        self.input_allowed_absences.setValue(3)
        self.input_allowed_absences.setPrefix("Devamsızlık hakkı: ")
        self.input_allowed_absences.setAlignment(Qt.AlignmentFlag.AlignCenter)

        form_layout.addWidget(self.input_course_code, 1)
        form_layout.addWidget(self.input_course_name, 2)
        form_layout.addWidget(self.input_total_sessions, 1)
        form_layout.addWidget(self.input_allowed_absences, 1)
        main_layout.addLayout(form_layout)

        buttons_layout = QHBoxLayout()
        self.btn_add = QPushButton("Ekle")
        self.btn_update = QPushButton("Güncelle")
        self.btn_delete = QPushButton("Sil")
        self.btn_clear = QPushButton("Temizle")

        self.btn_add.clicked.connect(self.handle_add)
        self.btn_update.clicked.connect(self.handle_update)
        self.btn_delete.clicked.connect(self.handle_delete)
        self.btn_clear.clicked.connect(self.clear_form)

        self.btn_add.setProperty("btnType", "add")
        self.btn_update.setProperty("btnType", "update")
        self.btn_delete.setProperty("btnType", "delete")
        self.btn_clear.setProperty("btnType", "clear")

        buttons_layout.addWidget(self.btn_add)
        buttons_layout.addWidget(self.btn_update)
        buttons_layout.addWidget(self.btn_delete)
        buttons_layout.addWidget(self.btn_clear)
        main_layout.addLayout(buttons_layout)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Ders kodu veya adına göre ara...")
        self.search_input.textChanged.connect(self.load_courses)
        main_layout.addWidget(self.search_input)

        self.table = QTableWidget()
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            [
                "ID",
                "Ders Kodu",
                "Ders Adı",
                "Toplam Oturum",
                "Devamsızlık Hakkı",
            ]
        )
        self.table.setColumnHidden(0, True)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Interactive)
        self.table.setColumnWidth(1, 150)
        self.table.setColumnWidth(3, 145)
        self.table.setColumnWidth(4, 155)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.cellClicked.connect(self.on_row_selected)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        main_layout.addWidget(self.table)

        self.load_courses()

    def load_courses(self) -> None:
        """Fetch and display courses matching the current search filter."""
        search_text = self.search_input.text().strip()
        courses = get_all_courses(search_text)
        self.course_count_label.setText(f"Toplam Ders: {len(courses)}")
        self.table.setRowCount(len(courses))

        for row_idx, course in enumerate(courses):
            for col_idx, value in enumerate(course):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row_idx, col_idx, item)

    def on_row_selected(self, row: int, column: int) -> None:
        """Populate form inputs with the clicked course row."""
        self.selected_course_id = int(self.table.item(row, 0).text())
        self.input_course_code.setText(self.table.item(row, 1).text())
        self.input_course_name.setText(self.table.item(row, 2).text())
        self.input_total_sessions.setValue(int(self.table.item(row, 3).text()))
        self.input_allowed_absences.setValue(int(self.table.item(row, 4).text()))

    def _validate_form(self) -> Optional[tuple[str, str, int, int]]:
        """Validate course form fields and return normalized values, or None on error."""
        is_code_valid, course_code = validate_course_code(self.input_course_code.text())
        if not is_code_valid:
            QMessageBox.warning(self, "Uyarı", course_code)
            return None

        is_name_valid, course_name = validate_course_name(self.input_course_name.text())
        if not is_name_valid:
            QMessageBox.warning(self, "Uyarı", course_name)
            return None

        total_sessions = self.input_total_sessions.value()
        allowed_absences = self.input_allowed_absences.value()
        if allowed_absences > total_sessions:
            QMessageBox.warning(
                self, "Uyarı", "Devamsızlık hakkı toplam oturum sayısından fazla olamaz!"
            )
            return None

        return course_code, course_name, total_sessions, allowed_absences

    def handle_add(self) -> None:
        """Validate inputs and add a new course to the database."""
        validated = self._validate_form()
        if validated is None:
            return

        is_saved, feedback_message = add_course(*validated)
        if is_saved:
            self.clear_form()
            self.load_courses()
        else:
            QMessageBox.warning(self, "Hata", feedback_message)

    def handle_update(self) -> None:
        """Validate inputs and update the currently selected course."""
        if self.selected_course_id is None:
            QMessageBox.warning(
                self, "Uyarı", "Lütfen güncellenecek dersi tablodan seçiniz!"
            )
            return

        validated = self._validate_form()
        if validated is None:
            return

        is_updated, feedback_message = update_course(self.selected_course_id, *validated)
        if is_updated:
            self.clear_form()
            self.load_courses()
        else:
            QMessageBox.warning(self, "Hata", feedback_message)

    def handle_delete(self) -> None:
        """Prompt for confirmation and delete the selected course."""
        if self.selected_course_id is None:
            QMessageBox.warning(
                self, "Uyarı", "Lütfen silinecek dersi tablodan seçiniz!"
            )
            return

        confirmation = QMessageBox.question(
            self,
            "Onay",
            "Seçili dersi silmek istediğinize emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if confirmation == QMessageBox.StandardButton.Yes:
            delete_course(self.selected_course_id)
            self.clear_form()
            self.load_courses()

    def clear_form(self) -> None:
        """Reset all input fields to their defaults and clear table selection."""
        self.selected_course_id = None
        self.input_course_code.clear()
        self.input_course_name.clear()
        self.input_total_sessions.setValue(14)
        self.input_allowed_absences.setValue(3)
        self.table.clearSelection()
