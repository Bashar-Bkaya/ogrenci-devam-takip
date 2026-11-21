import os
import sys
from PyQt6.QtWidgets import QApplication
from database.connection import init_db
from views.main_window import MainWindow

def load_stylesheet():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    qss_path = os.path.join(base_dir, "styles", "style.qss")
    if os.path.exists(qss_path):
        with open(qss_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

if __name__ == "__main__":
    init_db()

    app = QApplication(sys.argv)
    app.setStyleSheet(load_stylesheet())

    main_window = MainWindow()
    main_window.show()

    sys.exit(app.exec())