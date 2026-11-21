import os
import sys
from PyQt6.QtWidgets import QApplication
from database.connection import init_db
from views.main_window import MainWindow

# Get the correct file path for both normal execution and PyInstaller exe
def get_resource_path(relative_path):
    # Check if the app is running as a bundled exe inside a temp folder
    if hasattr(sys, "_MEIPASS"):
        # Return path from the temporary bundle directory
        return os.path.join(sys._MEIPASS, relative_path)
    # Return normal path during standard Python execution
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)


# Load the QSS stylesheet file
def load_stylesheet():
    # Resolve the stylesheet path
    qss_path = get_resource_path(os.path.join("styles", "style.qss"))
    # Read and return stylesheet content if the file exists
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