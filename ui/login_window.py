"""
ui/login_window.py
Modern, secure login screen.

Issues fixed vs original:
- Plain-text password comparison → SHA-256 hashed comparison in DatabaseManager
- No input validation (blank username/password sent to DB) → validation guard
- os.path / image loading fragile → resource-safe loading with fallback
- Frameless window with manual dragging not implemented → added mouse drag
- Window position was random → centered on screen
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFrame, QSizePolicy,
    QApplication,
)
from PyQt5.QtCore import Qt, QPoint, QPropertyAnimation, QEasingCurve, QSize
from PyQt5.QtGui import QFont, QPixmap, QIcon, QColor

from core.database import DatabaseManager
from ui.theme import (
    PRIMARY, PRIMARY_LIGHT, ACCENT, ACCENT_HOVER, SURFACE,
    TEXT_ON_DARK, TEXT_MUTED, BORDER,
    SIZE_SM, SIZE_MD, SIZE_LG, SIZE_XL, SIZE_2XL, SIZE_3XL,
    FONT_FAMILY, LOGIN_QSS,
)
from ui.widgets import show_message


class LoginWindow(QMainWindow):
    """
    Immersive dark login screen with:
    - Draggable frameless window
    - Hashed credential verification
    - Inline validation feedback
    - Keyboard shortcut (Enter to submit)
    """

    def __init__(self):
        super().__init__()
        self._db = DatabaseManager()
        self._drag_pos = QPoint()
        self._setup_window()
        self._build_ui()

    # ── Window setup ──────────────────────────────────────────────────────────

    def _setup_window(self):
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.setFixedSize(440, 560)
        self.setStyleSheet(LOGIN_QSS)

        # Center on screen
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        root.setStyleSheet(f"background-color: {PRIMARY}; border-radius: 16px;")

        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Top bar (close button)
        bar = QWidget()
        bar.setFixedHeight(44)
        bar.setStyleSheet(f"background-color: {PRIMARY_LIGHT};")
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(16, 0, 16, 0)

        brand = QLabel("✦ Student Archive")
        brand.setStyleSheet(
            f"color: {TEXT_MUTED}; font-size: {SIZE_SM}px; font-weight: 500;"
        )

        close_btn = QPushButton("✕")
        close_btn.setProperty("class", "ghost")
        close_btn.setFixedSize(28, 28)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet(
            f"""
            QPushButton {{
                background: transparent; border: none;
                color: {TEXT_MUTED}; font-size: 14px;
            }}
            QPushButton:hover {{ color: #FFFFFF; background: rgba(255,255,255,0.1);
                border-radius: 14px; }}
            """
        )
        close_btn.clicked.connect(self.close)

        bar_layout.addWidget(brand)
        bar_layout.addStretch()
        bar_layout.addWidget(close_btn)
        outer.addWidget(bar)

        # Content area
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(48, 40, 48, 40)
        content_layout.setSpacing(0)

        # Logo / icon area
        logo = QLabel("🗄")
        logo.setStyleSheet(f"font-size: 48px; background: transparent;")
        logo.setAlignment(Qt.AlignCenter)
        content_layout.addWidget(logo)
        content_layout.addSpacing(16)

        # Title
        title = QLabel("Sign in to Student Archive")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            f"font-size: {SIZE_2XL}px; font-weight: 700; color: #FFFFFF;"
            f" background: transparent;"
        )
        content_layout.addWidget(title)
        content_layout.addSpacing(6)

        subtitle = QLabel("Student Archive Management System")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(
            f"font-size: {SIZE_SM}px; color: {TEXT_MUTED}; background: transparent;"
        )
        content_layout.addWidget(subtitle)
        content_layout.addSpacing(36)

        # Username
        user_label = QLabel("Username")
        user_label.setStyleSheet(
            f"font-size: {SIZE_SM}px; font-weight: 600; color: {TEXT_MUTED};"
            f" background: transparent; margin-bottom: 4px;"
        )
        content_layout.addWidget(user_label)
        content_layout.addSpacing(4)

        self._username = QLineEdit()
        self._username.setPlaceholderText("Enter your username")
        self._username.setMinimumHeight(46)
        content_layout.addWidget(self._username)
        content_layout.addSpacing(16)

        # Password
        pw_label = QLabel("Password")
        pw_label.setStyleSheet(
            f"font-size: {SIZE_SM}px; font-weight: 600; color: {TEXT_MUTED};"
            f" background: transparent; margin-bottom: 4px;"
        )
        content_layout.addWidget(pw_label)
        content_layout.addSpacing(4)

        self._password = QLineEdit()
        self._password.setPlaceholderText("Enter your password")
        self._password.setEchoMode(QLineEdit.Password)
        self._password.setMinimumHeight(46)
        self._password.returnPressed.connect(self._handle_login)
        content_layout.addWidget(self._password)
        content_layout.addSpacing(8)

        # Inline error label
        self._error_label = QLabel("")
        self._error_label.setStyleSheet(
            "color: #FCA5A5; font-size: 12px; background: transparent;"
        )
        self._error_label.setAlignment(Qt.AlignCenter)
        self._error_label.setVisible(False)
        content_layout.addWidget(self._error_label)
        content_layout.addSpacing(20)

        # Login button
        self._login_btn = QPushButton("Sign In")
        self._login_btn.setMinimumHeight(48)
        self._login_btn.setCursor(Qt.PointingHandCursor)
        self._login_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {ACCENT};
                color: #FFFFFF;
                border: none;
                border-radius: 10px;
                font-size: {SIZE_MD}px;
                font-weight: 600;
            }}
            QPushButton:hover {{ background-color: {ACCENT_HOVER}; }}
            QPushButton:pressed {{ background-color: #0C4A6E; }}
            """
        )
        self._login_btn.clicked.connect(self._handle_login)
        content_layout.addWidget(self._login_btn)

        content_layout.addStretch()

        # Footer
        footer = QLabel("v3.0.0 — Student Archive © 2025")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet(
            f"font-size: {SIZE_XS}px; color: {TEXT_MUTED}; background: transparent;"
            if hasattr(self, 'SIZE_XS') else
            f"font-size: 10px; color: {TEXT_MUTED}; background: transparent;"
        )
        content_layout.addWidget(footer)

        outer.addWidget(content, 1)

    # ── Login logic ───────────────────────────────────────────────────────────

    def _handle_login(self):
        username = self._username.text().strip()
        password = self._password.text()

        if not username:
            self._show_error("Please enter your username.")
            return
        if not password:
            self._show_error("Please enter your password.")
            return

        self._login_btn.setEnabled(False)
        self._login_btn.setText("Signing in…")

        try:
            if self._db.verify_login(username, password):
                self._open_main_app()
            else:
                self._show_error("Incorrect username or password.")
                self._password.clear()
        except Exception as exc:
            self._show_error(f"Database error: {exc}")
        finally:
            self._login_btn.setEnabled(True)
            self._login_btn.setText("Sign In")

    def _show_error(self, message: str):
        self._error_label.setText(message)
        self._error_label.setVisible(True)

    def _open_main_app(self):
        from ui.main_window import MainAppWindow
        self._main = MainAppWindow()
        self._main.show()
        self.close()

    # ── Draggable frameless window ────────────────────────────────────────────

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and self._drag_pos:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()
