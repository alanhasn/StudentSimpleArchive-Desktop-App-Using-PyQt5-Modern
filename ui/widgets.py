"""
ui/widgets.py
Reusable, styled widget components.

Replaces the pattern of copy-pasting QMessageBox style strings across 30+
call sites in the original codebase. DRY, consistent, and easy to update.
"""

import base64
import os
from typing import Optional

from PyQt5.QtWidgets import (
    QMessageBox, QLabel, QPushButton, QFrame, QHBoxLayout,
    QVBoxLayout, QWidget, QSizePolicy, QTableWidget, QHeaderView,
    QAbstractItemView, QLineEdit, QApplication,
)
from PyQt5.QtCore import Qt, QSize, pyqtSignal
from PyQt5.QtGui import QPixmap, QImage, QIcon, QColor, QPainter, QPainterPath

from ui.theme import (
    PRIMARY, ACCENT, ACCENT_LIGHT, SURFACE, SURFACE_ALT, BORDER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED, TEXT_ON_DARK,
    DANGER, SUCCESS, WARNING,
    SIZE_SM, SIZE_MD, SIZE_LG, SIZE_XL, SIZE_2XL,
    RADIUS_MD, RADIUS_LG, FONT_FAMILY,
)


# ──────────────────────────────────────────────────────────────────────────────
#  Message Box
# ──────────────────────────────────────────────────────────────────────────────

_MSG_QSS = f"""
QMessageBox {{
    background-color: {SURFACE};
    font-family: "{FONT_FAMILY}";
}}
QMessageBox QLabel {{
    color: {TEXT_PRIMARY};
    font-size: {SIZE_MD}px;
    min-width: 280px;
}}
QMessageBox QPushButton {{
    background-color: {ACCENT};
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 8px 24px;
    font-size: {SIZE_MD}px;
    font-weight: 600;
    min-width: 90px;
}}
QMessageBox QPushButton:hover {{
    background-color: #0284C7;
}}
"""


def show_message(
    parent,
    title: str,
    text: str,
    kind: str = "info",      # "info" | "warning" | "error" | "question"
) -> Optional[QMessageBox.StandardButton]:
    """Show a styled QMessageBox. Returns the clicked button for 'question'."""
    box = QMessageBox(parent)
    box.setWindowTitle(title)
    box.setText(text)
    box.setStyleSheet(_MSG_QSS)

    icon_map = {
        "info":     QMessageBox.Information,
        "warning":  QMessageBox.Warning,
        "error":    QMessageBox.Critical,
        "question": QMessageBox.Question,
    }
    box.setIcon(icon_map.get(kind, QMessageBox.Information))

    if kind == "question":
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        box.setDefaultButton(QMessageBox.No)

    return box.exec_()


# ──────────────────────────────────────────────────────────────────────────────
#  Stat Card
# ──────────────────────────────────────────────────────────────────────────────

class StatCard(QFrame):
    """Displays a single metric with a large number and a label."""

    def __init__(self, label: str, value: str = "0",
                 accent_color: str = ACCENT, parent=None):
        super().__init__(parent)
        self.setProperty("class", "card")
        self.setMinimumSize(160, 100)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(4)

        self._value_label = QLabel(value)
        self._value_label.setProperty("class", "stat-value")
        self._value_label.setStyleSheet(
            f"font-size: {SIZE_2XL}px; font-weight: 700; color: {accent_color};"
        )
        self._value_label.setAlignment(Qt.AlignLeft)

        self._text_label = QLabel(label)
        self._text_label.setProperty("class", "stat-label")
        self._text_label.setStyleSheet(
            f"font-size: {SIZE_SM}px; color: {TEXT_SECONDARY}; font-weight: 500;"
        )

        layout.addWidget(self._value_label)
        layout.addWidget(self._text_label)
        layout.addStretch()

    def set_value(self, value: str):
        self._value_label.setText(value)


# ──────────────────────────────────────────────────────────────────────────────
#  Section Header
# ──────────────────────────────────────────────────────────────────────────────

class SectionHeader(QWidget):
    """Title + optional subtitle + optional action buttons on the right."""

    def __init__(self, title: str, subtitle: str = "", parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        self._title = QLabel(title)
        self._title.setStyleSheet(
            f"font-size: {SIZE_XL}px; font-weight: 700; color: {TEXT_PRIMARY};"
        )
        text_layout.addWidget(self._title)

        if subtitle:
            sub = QLabel(subtitle)
            sub.setStyleSheet(f"font-size: {SIZE_SM}px; color: {TEXT_SECONDARY};")
            text_layout.addWidget(sub)

        layout.addLayout(text_layout)
        layout.addStretch()

        self._actions = QHBoxLayout()
        self._actions.setSpacing(8)
        layout.addLayout(self._actions)

    def add_action(self, button: QPushButton):
        self._actions.addWidget(button)

    def set_title(self, text: str):
        self._title.setText(text)


# ──────────────────────────────────────────────────────────────────────────────
#  Search Bar
# ──────────────────────────────────────────────────────────────────────────────

class SearchBar(QWidget):
    search_triggered = pyqtSignal(str)
    cleared = pyqtSignal()

    def __init__(self, placeholder: str = "Search…", parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self._input = QLineEdit()
        self._input.setPlaceholderText(placeholder)
        self._input.setMinimumHeight(38)
        self._input.setStyleSheet(
            f"""
            QLineEdit {{
                background: {SURFACE_ALT};
                border: 1.5px solid {BORDER};
                border-radius: 20px;
                padding: 6px 14px 6px 38px;
                font-size: {SIZE_MD}px;
                color: {TEXT_PRIMARY};
            }}
            QLineEdit:focus {{
                border-color: {ACCENT};
                background: #FFFFFF;
            }}
            """
        )
        self._input.returnPressed.connect(self._on_search)

        btn = QPushButton("Search")
        btn.setMinimumHeight(38)
        btn.clicked.connect(self._on_search)

        clear = QPushButton("Clear")
        clear.setProperty("class", "secondary")
        clear.setMinimumHeight(38)
        clear.clicked.connect(self._on_clear)

        layout.addWidget(self._input, 1)
        layout.addWidget(btn)
        layout.addWidget(clear)

    def _on_search(self):
        self.search_triggered.emit(self._input.text().strip())

    def _on_clear(self):
        self._input.clear()
        self.cleared.emit()

    def text(self) -> str:
        return self._input.text().strip()


# ──────────────────────────────────────────────────────────────────────────────
#  Modern Table
# ──────────────────────────────────────────────────────────────────────────────

class ModernTable(QTableWidget):
    """Pre-configured QTableWidget with consistent styling."""

    def __init__(self, headers: list, parent=None):
        super().__init__(parent)
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        self.setRowCount(0)

        # Behavior
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setAlternatingRowColors(True)
        self.setSortingEnabled(True)
        self.verticalHeader().setVisible(False)

        # Resize policy
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setHighlightSections(False)

        # Row height
        self.verticalHeader().setDefaultSectionSize(44)

    def populate(self, rows: list, columns: list):
        """Fill table from a list of dicts using `columns` as key order."""
        from PyQt5.QtWidgets import QTableWidgetItem
        self.setSortingEnabled(False)
        self.setRowCount(0)
        for row_data in rows:
            pos = self.rowCount()
            self.insertRow(pos)
            for col, key in enumerate(columns):
                val = str(row_data.get(key, "") or "")
                self.setItem(pos, col, QTableWidgetItem(val))
        self.setSortingEnabled(True)

    def selected_row_data(self) -> Optional[int]:
        """Return the currently selected row index, or None."""
        rows = self.selectionModel().selectedRows()
        return rows[0].row() if rows else None


# ──────────────────────────────────────────────────────────────────────────────
#  Avatar / Image Label
# ──────────────────────────────────────────────────────────────────────────────

class AvatarLabel(QLabel):
    """Displays a base64-encoded image as a circular avatar."""

    def __init__(self, size: int = 80, parent=None):
        super().__init__(parent)
        self._size = size
        self.setFixedSize(size, size)
        self.setAlignment(Qt.AlignCenter)
        self._show_placeholder()

    def _show_placeholder(self):
        self.setText("📷")
        self.setStyleSheet(
            f"""
            QLabel {{
                background-color: {SURFACE_ALT};
                border: 2px dashed {BORDER};
                border-radius: {self._size // 2}px;
                font-size: {self._size // 3}px;
                color: {TEXT_MUTED};
            }}
            """
        )

    def set_image_b64(self, b64_data: Optional[str]):
        if not b64_data:
            self._show_placeholder()
            return
        try:
            raw = base64.b64decode(b64_data)
            img = QImage.fromData(raw)
            if img.isNull():
                self._show_placeholder()
                return
            pix = QPixmap.fromImage(img).scaled(
                self._size, self._size,
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation,
            )
            # Clip to circle
            result = QPixmap(self._size, self._size)
            result.fill(Qt.transparent)
            painter = QPainter(result)
            painter.setRenderHint(QPainter.Antialiasing)
            path = QPainterPath()
            path.addEllipse(0, 0, self._size, self._size)
            painter.setClipPath(path)
            painter.drawPixmap(0, 0, pix)
            painter.end()

            self.setPixmap(result)
            self.setStyleSheet(
                f"border-radius: {self._size // 2}px; border: 2px solid {BORDER};"
            )
        except Exception:
            self._show_placeholder()


# ──────────────────────────────────────────────────────────────────────────────
#  Separator
# ──────────────────────────────────────────────────────────────────────────────

class HSeparator(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.HLine)
        self.setStyleSheet(f"color: {BORDER}; background-color: {BORDER};")
        self.setFixedHeight(1)


# ──────────────────────────────────────────────────────────────────────────────
#  Badge
# ──────────────────────────────────────────────────────────────────────────────

class Badge(QLabel):
    """Small colored pill label for status indicators."""

    _COLORS = {
        "default": (SURFACE_ALT, TEXT_SECONDARY),
        "success": ("#DCFCE7", "#15803D"),
        "warning": ("#FEF9C3", "#A16207"),
        "danger":  ("#FEE2E2", "#B91C1C"),
        "info":    (ACCENT_LIGHT, "#0369A1"),
    }

    def __init__(self, text: str, variant: str = "default", parent=None):
        super().__init__(text, parent)
        bg, fg = self._COLORS.get(variant, self._COLORS["default"])
        self.setStyleSheet(
            f"""
            QLabel {{
                background-color: {bg};
                color: {fg};
                border-radius: 10px;
                padding: 2px 10px;
                font-size: {SIZE_XS}px;
                font-weight: 600;
            }}
            """
        )
        self.setAlignment(Qt.AlignCenter)
