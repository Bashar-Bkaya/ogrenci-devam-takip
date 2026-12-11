import os
import sys
from PyQt6.QtWidgets import QApplication

from database.connection import init_db
from views.main_window import MainWindow


def get_resource_path(relative_path: str) -> str:
    """Resolve resource paths for both source execution and PyInstaller bundles."""
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)


def load_stylesheet() -> str:
    """Load the application QSS stylesheet and resolve bundled icon paths."""
    qss_path = get_resource_path(os.path.join("styles", "style.qss"))
    if os.path.exists(qss_path):
        with open(qss_path, "r", encoding="utf-8") as file:
            qss = file.read()
        icons_dir = get_resource_path(os.path.join("styles", "icons")).replace("\\", "/")
        return qss.replace("__ICONS_DIR__", icons_dir)
    return ""


def main() -> None:
    """Initialize the database and launch the desktop application."""
    init_db()

    app = QApplication(sys.argv)
    app.setStyleSheet(load_stylesheet())

    main_window = MainWindow()
    main_window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
