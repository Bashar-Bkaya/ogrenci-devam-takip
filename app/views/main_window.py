from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QStackedWidget,
)
from PyQt6.QtCore import Qt

from views.students_page import StudentsPage
from views.courses_page import CoursesPage
from views.attendance_page import AttendancePage
from views.dashboard_page import DashboardPage
from views.reports_page import ReportsPage

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Öğrenci Devam Takip Otomasyonu")
        self.resize(1000, 650)

        # Create central widget and main horizontal layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        sidebar_widget = QWidget()
        sidebar_widget.setObjectName("sidebar")
        sidebar_widget.setFixedWidth(210)
        sidebar_layout = QVBoxLayout(sidebar_widget)
        sidebar_layout.setContentsMargins(10, 15, 10, 15)
        sidebar_layout.setSpacing(8)

        # Sidebar buttons list
        self.nav_buttons = [
            QPushButton("Dashboard"),
            QPushButton("Öğrenciler"),
            QPushButton("Dersler"),
            QPushButton("Yoklama"),
            QPushButton("Raporlar"),
        ]

        for index, btn in enumerate(self.nav_buttons):
            btn.clicked.connect(lambda checked, i=index: self.switch_page(i))
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        # Stacked content area
        self.pages_stack = QStackedWidget()
        self.pages_stack.addWidget(DashboardPage())
        self.pages_stack.addWidget(StudentsPage())
        self.pages_stack.addWidget(CoursesPage())
        self.pages_stack.addWidget(AttendancePage())
        self.pages_stack.addWidget(ReportsPage())

        main_layout.addWidget(sidebar_widget)
        main_layout.addWidget(self.pages_stack)

        # Set first page (Dashboard) as active by default
        self.switch_page(0)

    def switch_page(self, index):
        self.pages_stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", "true" if i == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)