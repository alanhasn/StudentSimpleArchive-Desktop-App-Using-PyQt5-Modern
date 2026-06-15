"""
Student Archive — Main Entry Point
Modernized production-grade student archive management system.
"""

import sys
import os

# Ensure the project root is in the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from ui.login_window import LoginWindow
from core.database import DatabaseManager


def main():
    # Enable high-DPI scaling
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("Student Archive")
    app.setApplicationVersion("3.0.0")
    app.setOrganizationName("Student Archive")

    # Set application-wide font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Initialize database on startup
    db = DatabaseManager()
    db.initialize()

    # Launch login window
    window = LoginWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
