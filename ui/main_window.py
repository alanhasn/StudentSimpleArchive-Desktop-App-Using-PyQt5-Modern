"""
ui/main_window.py
Main application shell with a modern sidebar navigation.

Architecture:
  MainAppWindow
    ├── _sidebar  (QFrame, dark primary)
    │     ├── logo
    │     ├── nav buttons (Students, Grades, Stats)
    │     └── footer (version, logout)
    └── _stack    (QStackedWidget)
          ├── StudentsPage
          ├── GradesPage
          └── StatsPage
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget, QSizePolicy,
    QAction, QMenuBar, QStatusBar,
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon

from core.database import DatabaseManager
from ui.theme import (
    PRIMARY, PRIMARY_LIGHT, ACCENT, ACCENT_LIGHT,
    SURFACE, TEXT_ON_DARK, TEXT_MUTED, TEXT_SECONDARY,
    SIZE_SM, SIZE_MD, SIZE_LG, SIZE_XL,
    GLOBAL_QSS, FONT_FAMILY,
)
from ui.widgets import StatCard, show_message


class NavButton(QPushButton):
    """Sidebar navigation item."""

    _NORMAL = f"""
        QPushButton {{
            background: transparent;
            color: {TEXT_MUTED};
            border: none;
            border-radius: 8px;
            padding: 10px 16px;
            font-size: {SIZE_MD}px;
            font-weight: 500;
            text-align: left;
        }}
        QPushButton:hover {{
            background: rgba(255,255,255,0.08);
            color: #FFFFFF;
        }}
    """
    _ACTIVE = f"""
        QPushButton {{
            background: rgba(14, 165, 233, 0.18);
            color: {ACCENT};
            border: none;
            border-left: 3px solid {ACCENT};
            border-radius: 8px;
            padding: 10px 16px;
            font-size: {SIZE_MD}px;
            font-weight: 600;
            text-align: left;
        }}
    """

    def __init__(self, icon: str, label: str, parent=None):
        super().__init__(f"  {icon}  {label}", parent)
        self.setMinimumHeight(44)
        self.setCursor(Qt.PointingHandCursor)
        self.setCheckable(True)
        self._update_style(False)
        self.toggled.connect(self._update_style)

    def _update_style(self, checked: bool):
        self.setStyleSheet(self._ACTIVE if checked else self._NORMAL)


class MainAppWindow(QMainWindow):
    """
    Top-level window after successful login.
    Uses a sidebar + stacked pages pattern — far more scalable than
    the original's nested QTabWidget + absolute positioning.
    """

    def __init__(self):
        super().__init__()
        self._db = DatabaseManager()
        self._setup_window()
        self._build_menu()
        self._build_ui()
        self._update_status()

    # ── Window ────────────────────────────────────────────────────────────────

    def _setup_window(self):
        self.setWindowTitle("Student Archive — Student Management")
        self.resize(1440, 860)
        self.setMinimumSize(1024, 640)
        self.setStyleSheet(GLOBAL_QSS)

        # Center on screen
        from PyQt5.QtWidgets import QApplication
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    # ── Menu bar ──────────────────────────────────────────────────────────────

    def _build_menu(self):
        mb = self.menuBar()

        file_menu = mb.addMenu("File")
        about_act = QAction("About Student Archive", self)
        about_act.triggered.connect(self._show_about)
        usage_act = QAction("Usage Guide", self)
        usage_act.triggered.connect(self._show_usage)
        exit_act = QAction("Exit", self)
        exit_act.setShortcut("Ctrl+Q")
        exit_act.triggered.connect(self.close)
        file_menu.addAction(about_act)
        file_menu.addAction(usage_act)
        file_menu.addSeparator()
        file_menu.addAction(exit_act)

        help_menu = mb.addMenu("Help")
        help_menu.addAction(about_act)

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_sidebar())
        root.addWidget(self._build_content(), 1)

        # Status bar
        self._status = QStatusBar()
        self._status.setFixedHeight(28)
        self.setStatusBar(self._status)

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setProperty("class", "sidebar")
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet(
            f"background-color: {PRIMARY}; border: none;"
        )

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 20, 12, 16)
        layout.setSpacing(4)

        # Logo
        logo_area = QLabel("Student Archive")
        logo_area.setStyleSheet(
            f"color: #FFFFFF; font-size: {SIZE_XL}px; font-weight: 700;"
            f" padding: 8px 8px 24px 8px; background: transparent;"
        )
        layout.addWidget(logo_area)

        # Nav section label
        nav_label = QLabel("NAVIGATION")
        nav_label.setStyleSheet(
            f"color: {TEXT_MUTED}; font-size: 10px; font-weight: 700;"
            f" letter-spacing: 1px; padding: 4px 8px; background: transparent;"
        )
        layout.addWidget(nav_label)

        # Nav buttons
        self._nav_students = NavButton("👥", "Students")
        self._nav_grades   = NavButton("📊", "Grades")
        self._nav_stats    = NavButton("📈", "Statistics")

        self._nav_buttons = [
            self._nav_students,
            self._nav_grades,
            self._nav_stats,
        ]
        for btn in self._nav_buttons:
            btn.clicked.connect(self._on_nav)
            layout.addWidget(btn)

        layout.addStretch()

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet(f"color: {PRIMARY_LIGHT};")
        layout.addWidget(div)
        layout.addSpacing(8)

        # Version
        ver = QLabel("v3.0.0")
        ver.setStyleSheet(
            f"color: {TEXT_MUTED}; font-size: 10px; padding: 2px 8px;"
            f" background: transparent;"
        )
        layout.addWidget(ver)

        # Logout
        logout = QPushButton("⎋  Logout")
        logout.setStyleSheet(
            f"""
            QPushButton {{
                background: transparent; color: {TEXT_MUTED};
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px; padding: 8px 12px;
                font-size: {SIZE_SM}px; text-align: left;
            }}
            QPushButton:hover {{
                background: rgba(239,68,68,0.15); color: #FCA5A5;
                border-color: rgba(239,68,68,0.3);
            }}
            """
        )
        logout.setCursor(Qt.PointingHandCursor)
        logout.clicked.connect(self._logout)
        layout.addWidget(logout)

        # Select first tab
        self._nav_students.setChecked(True)
        return sidebar

    def _build_content(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._stack = QStackedWidget()

        from ui.pages.students_page import StudentsPage
        from ui.pages.grades_page import GradesPage
        from ui.pages.stats_page import StatsPage

        self._page_students = StudentsPage(self._db)
        self._page_grades   = GradesPage(self._db)
        self._page_stats    = StatsPage(self._db)

        self._stack.addWidget(self._page_students)
        self._stack.addWidget(self._page_grades)
        self._stack.addWidget(self._page_stats)

        layout.addWidget(self._stack)
        return container

    # ── Navigation ────────────────────────────────────────────────────────────

    def _on_nav(self):
        sender = self.sender()
        pages = {
            self._nav_students: (0, self._page_students),
            self._nav_grades:   (1, self._page_grades),
            self._nav_stats:    (2, self._page_stats),
        }
        for btn in self._nav_buttons:
            btn.setChecked(btn is sender)

        idx, page = pages.get(sender, (0, self._page_students))
        self._stack.setCurrentIndex(idx)
        if hasattr(page, "refresh"):
            page.refresh()

    def _update_status(self):
        try:
            stats = self._db.get_stats()
            self._status.showMessage(
                f"  Students: {stats['students']}   |   "
                f"Grade records: {stats['grades']}   |   "
                f"Countries: {stats['countries']}   "
            )
        except Exception:
            pass

    # ── Actions ───────────────────────────────────────────────────────────────

    def _logout(self):
        result = show_message(
            self, "Logout", "Are you sure you want to log out?", "question"
        )
        if result == show_message.__class__:
            pass
        from PyQt5.QtWidgets import QMessageBox
        box = QMessageBox(self)
        box.setWindowTitle("Logout")
        box.setText("Are you sure you want to log out?")
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        box.setDefaultButton(QMessageBox.No)
        if box.exec_() == QMessageBox.Yes:
            from ui.login_window import LoginWindow
            self._login = LoginWindow()
            self._login.show()
            self.close()

    def _show_about(self):
        show_message(
            self, "About Student Archive",
            "<b>Student Archive v3.0.0</b><br><br>"
            "A modern student information and grade management system.<br><br>"
            "<b>Project Manager:</b> H. Ciwan<br>"
            "<b>Development Lead:</b> Alan Hassan<br><br>"
            "Built with Python 3 + PyQt5",
            "info",
        )

    def _show_usage(self):
        show_message(
            self, "Usage Guide",
            "<b>Students tab:</b> Add, edit, search, and delete student records.<br><br>"
            "<b>Grades tab:</b> Record and manage subject scores per student.<br><br>"
            "<b>Statistics tab:</b> View summary metrics across all records.<br><br>"
            "<b>Tip:</b> Click any row to select it, then use the action buttons "
            "to edit or delete.",
            "info",
        )
