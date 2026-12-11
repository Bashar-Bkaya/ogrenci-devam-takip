from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QShowEvent
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from database.attendance_repo import get_dashboard_stats, get_recent_attendance


class DashboardPage(QWidget):
    """Overview page displaying summary KPI cards and the latest attendance entries."""

    def __init__(self) -> None:
        super().__init__()

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)

        title_label = QLabel("Genel Bakış (Dashboard)")
        title_label.setObjectName("page_title")
        main_layout.addWidget(title_label)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        card_students, self.lbl_students_count = self.create_stat_card(
            "Toplam Öğrenci", "0", "#2563eb"
        )
        card_courses, self.lbl_courses_count = self.create_stat_card(
            "Toplam Ders", "0", "#7c3aed"
        )
        card_attendance, self.lbl_attendance_count = self.create_stat_card(
            "Yapılan Yoklama (Oturum)", "0", "#d97706"
        )
        card_rate, self.lbl_rate_count = self.create_stat_card(
            "Genel Katılım Oranı", "%0", "#059669"
        )

        cards_layout.addWidget(card_students)
        cards_layout.addWidget(card_courses)
        cards_layout.addWidget(card_attendance)
        cards_layout.addWidget(card_rate)
        main_layout.addLayout(cards_layout)

        recent_title = QLabel("Son Yoklama Kayıtları (Son 5 İşlem)")
        recent_title.setObjectName("section_title")
        main_layout.addWidget(recent_title)

        self.recent_table = QTableWidget()
        self.recent_table.verticalHeader().setDefaultSectionSize(40)
        self.recent_table.setAlternatingRowColors(True)
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.setColumnCount(5)
        self.recent_table.setHorizontalHeaderLabels(
            ["Öğrenci No", "Ad Soyad", "Ders", "Tarih", "Durum"]
        )
        header = self.recent_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Interactive)
        self.recent_table.setColumnWidth(0, 130)
        self.recent_table.setColumnWidth(1, 185)
        self.recent_table.setColumnWidth(3, 125)
        self.recent_table.setColumnWidth(4, 120)
        self.recent_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.recent_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        main_layout.addWidget(self.recent_table)

        self.load_dashboard_data()

    def create_stat_card(
        self, title_text: str, initial_value: str, accent_color: str
    ) -> tuple[QFrame, QLabel]:
        """Build a styled metric card with a colored top accent bar."""
        card = QFrame()
        card.setFrameShape(QFrame.Shape.StyledPanel)
        card.setStyleSheet(
            f"""
            QFrame {{
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-top: 4px solid {accent_color};
                border-radius: 8px;
                padding: 15px;
            }}
            """
        )

        card_layout = QVBoxLayout(card)

        title = QLabel(title_text)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 13px; font-weight: 600; color: #64748b; border: none;")

        value_label = QLabel(initial_value)
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setStyleSheet(
            f"font-size: 28px; font-weight: bold; color: {accent_color}; border: none;"
        )

        card_layout.addWidget(title)
        card_layout.addWidget(value_label)
        return card, value_label

    def showEvent(self, event: QShowEvent) -> None:
        """Refresh dashboard metrics whenever the page becomes visible."""
        super().showEvent(event)
        self.load_dashboard_data()

    def load_dashboard_data(self) -> None:
        """Reload KPI card totals and the five most recent attendance records."""
        students_count, courses_count, attendance_count, rate = get_dashboard_stats()
        self.lbl_students_count.setText(str(students_count))
        self.lbl_courses_count.setText(str(courses_count))
        self.lbl_attendance_count.setText(str(attendance_count))
        self.lbl_rate_count.setText(f"%{rate}")

        recent_records = get_recent_attendance(5)
        self.recent_table.setRowCount(len(recent_records))

        for row_idx, record in enumerate(recent_records):
            for col_idx, value in enumerate(record):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if col_idx == 4:
                    if value == "Present":
                        item.setText("Var")
                        item.setBackground(QColor("#dcfce7"))
                        item.setForeground(QColor("#166534"))
                    else:
                        item.setText("Yok")
                        item.setBackground(QColor("#fee2e2"))
                        item.setForeground(QColor("#991b1b"))
                self.recent_table.setItem(row_idx, col_idx, item)
