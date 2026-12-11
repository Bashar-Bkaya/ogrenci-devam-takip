from typing import Optional
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from database.student_repo import (
    add_student,
    delete_student,
    get_all_students,
    update_student,
)
from validators import validate_person_name, validate_student_no


class StudentsPage(QWidget):
    """CRUD management page for creating, searching, updating, and deleting students."""

    def __init__(self) -> None:
        super().__init__()
        self.selected_student_id: Optional[int] = None

        main_layout = QVBoxLayout(self)

        title_label = QLabel("Öğrenci Yönetimi")
        title_label.setObjectName("page_title")
        main_layout.addWidget(title_label)

        self.student_count_label = QLabel("Toplam Öğrenci: 0")
        self.student_count_label.setObjectName("meta_label")
        main_layout.addWidget(self.student_count_label)

        form_layout = QHBoxLayout()
        self.input_student_no = QLineEdit()
        self.input_student_no.setPlaceholderText("Öğrenci No")

        self.input_first_name = QLineEdit()
        self.input_first_name.setPlaceholderText("Ad")

        self.input_last_name = QLineEdit()
        self.input_last_name.setPlaceholderText("Soyad")

        form_layout.addWidget(self.input_student_no)
        form_layout.addWidget(self.input_first_name)
        form_layout.addWidget(self.input_last_name)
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
        self.search_input.setPlaceholderText("Öğrenci no, ad veya soyada göre ara...")
        self.search_input.textChanged.connect(self.load_students)
        main_layout.addWidget(self.search_input)

        self.table = QTableWidget()
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Öğrenci No", "Ad", "Soyad"])
        self.table.setColumnHidden(0, True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.cellClicked.connect(self.on_row_selected)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        main_layout.addWidget(self.table)

        self.load_students()

    def load_students(self) -> None:
        """Fetch and display students matching the current search filter."""
        search_text = self.search_input.text().strip()
        students = get_all_students(search_text)
        self.student_count_label.setText(f"Toplam Öğrenci: {len(students)}")
        self.table.setRowCount(len(students))

        for row_idx, student in enumerate(students):
            for col_idx, value in enumerate(student):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row_idx, col_idx, item)

    def on_row_selected(self, row: int, column: int) -> None:
        """Populate form inputs with the clicked student row."""
        self.selected_student_id = int(self.table.item(row, 0).text())
        self.input_student_no.setText(self.table.item(row, 1).text())
        self.input_first_name.setText(self.table.item(row, 2).text())
        self.input_last_name.setText(self.table.item(row, 3).text())

    def _validate_form(self) -> Optional[tuple[str, str, str]]:
        """Validate student form fields and return normalized values, or None on error."""
        is_no_valid, student_no = validate_student_no(self.input_student_no.text())
        if not is_no_valid:
            QMessageBox.warning(self, "Uyarı", student_no)
            return None

        is_first_valid, first_name = validate_person_name(self.input_first_name.text(), "Ad")
        if not is_first_valid:
            QMessageBox.warning(self, "Uyarı", first_name)
            return None

        is_last_valid, last_name = validate_person_name(self.input_last_name.text(), "Soyad")
        if not is_last_valid:
            QMessageBox.warning(self, "Uyarı", last_name)
            return None

        return student_no, first_name, last_name

    def handle_add(self) -> None:
        """Validate inputs and add a new student to the database."""
        validated = self._validate_form()
        if validated is None:
            return

        is_saved, feedback_message = add_student(*validated)
        if is_saved:
            self.clear_form()
            self.load_students()
        else:
            QMessageBox.warning(self, "Hata", feedback_message)

    def handle_update(self) -> None:
        """Validate inputs and update the currently selected student."""
        if self.selected_student_id is None:
            QMessageBox.warning(
                self, "Uyarı", "Lütfen güncellenecek öğrenciyi tablodan seçiniz!"
            )
            return

        validated = self._validate_form()
        if validated is None:
            return

        is_updated, feedback_message = update_student(self.selected_student_id, *validated)
        if is_updated:
            self.clear_form()
            self.load_students()
        else:
            QMessageBox.warning(self, "Hata", feedback_message)

    def handle_delete(self) -> None:
        """Prompt for confirmation and delete the selected student."""
        if self.selected_student_id is None:
            QMessageBox.warning(
                self, "Uyarı", "Lütfen silinecek öğrenciyi tablodan seçiniz!"
            )
            return

        confirmation = QMessageBox.question(
            self,
            "Onay",
            "Seçili öğrenciyi silmek istediğinize emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if confirmation == QMessageBox.StandardButton.Yes:
            delete_student(self.selected_student_id)
            self.clear_form()
            self.load_students()

    def clear_form(self) -> None:
        """Reset all input fields and clear table selection."""
        self.selected_student_id = None
        self.input_student_no.clear()
        self.input_first_name.clear()
        self.input_last_name.clear()
        self.table.clearSelection()
