# Import required UI widgets from PyQt6
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
# Import dashboard database functions
from database.attendance_repo import get_dashboard_stats, get_recent_attendance


# Define the DashboardPage class inheriting from QWidget
class DashboardPage(QWidget):
    # Constructor to build the dashboard UI
    def __init__(self):
        # Initialize parent QWidget class
        super().__init__()

        # Create main vertical layout with comfortable spacing
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)

        # Page Title
        title_label = QLabel("Genel Bakış (Dashboard)")
        title_label.setStyleSheet("font-size: 22px; font-weight: bold;")
        main_layout.addWidget(title_label)

        # Horizontal layout for the 4 summary cards
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        # Create 4 summary cards with distinct accent colors
        card_students, self.lbl_students_count = self.create_stat_card("Toplam Öğrenci", "0", "#3498db")
        card_courses, self.lbl_courses_count = self.create_stat_card("Toplam Ders", "0", "#9b59b6")
        card_attendance, self.lbl_attendance_count = self.create_stat_card("Yapılan Yoklama (Oturum)", "0", "#e67e22")
        card_rate, self.lbl_rate_count = self.create_stat_card("Genel Katılım Oranı", "%0", "#2ecc71")

        cards_layout.addWidget(card_students)
        cards_layout.addWidget(card_courses)
        cards_layout.addWidget(card_attendance)
        cards_layout.addWidget(card_rate)
        main_layout.addLayout(cards_layout)

        # Section Title for Recent Activity Table
        recent_title = QLabel("Son Yoklama Kayıtları (Son 5 İşlem)")
        recent_title.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 10px;")
        main_layout.addWidget(recent_title)

        # Recent Attendance Table
        self.recent_table = QTableWidget()
        self.recent_table.verticalHeader().setDefaultSectionSize(38)
        self.recent_table.setStyleSheet("font-size: 15px;")
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.setColumnCount(5)
        self.recent_table.setHorizontalHeaderLabels(["Öğrenci No", "Ad Soyad", "Ders", "Tarih", "Durum"])
        self.recent_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.recent_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.recent_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        main_layout.addWidget(self.recent_table)

        # Load initial data
        self.load_dashboard_data()

    # Helper method to create a styled summary card with a colored top border
    def create_stat_card(self, title_text, initial_value, accent_color):
        card = QFrame()
        card.setFrameShape(QFrame.Shape.StyledPanel)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #ffffff;
                border: 1px solid #dcdde1;
                border-top: 4px solid {accent_color};
                border-radius: 8px;
                padding: 15px;
            }}
        """)

        card_layout = QVBoxLayout(card)

        title = QLabel(title_text)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 14px; color: #57606f; border: none;")

        value_label = QLabel(initial_value)
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setStyleSheet(f"font-size: 28px; font-weight: bold; color: {accent_color}; border: none;")

        card_layout.addWidget(title)
        card_layout.addWidget(value_label)

        return card, value_label

    # Refresh dashboard automatically whenever this page is opened
    def showEvent(self, event):
        super().showEvent(event)
        self.load_dashboard_data()

    # Function to load both card statistics and recent records table
    def load_dashboard_data(self):
        # 1. Update cards
        students_count, courses_count, attendance_count, rate = get_dashboard_stats()
        self.lbl_students_count.setText(str(students_count))
        self.lbl_courses_count.setText(str(courses_count))
        self.lbl_attendance_count.setText(str(attendance_count))
        self.lbl_rate_count.setText(f"%{rate}")

        # 2. Update recent attendance table
        recent_records = get_recent_attendance(5)
        self.recent_table.setRowCount(len(recent_records))

        for row_idx, record in enumerate(recent_records):
            for col_idx, value in enumerate(record):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                # Highlight status column (index 4) with clear text colors
                if col_idx == 4:
                    if value == "Present":
                        item.setText("Var")
                        item.setBackground(QColor("#ccffcc"))
                        item.setForeground(QColor("#145a32"))
                    else:
                        item.setText("Yok")
                        item.setBackground(QColor("#ffcccc"))
                        item.setForeground(QColor("#78281f"))
                self.recent_table.setItem(row_idx, col_idx, item)