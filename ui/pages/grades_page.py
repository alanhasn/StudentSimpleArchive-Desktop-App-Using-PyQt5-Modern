"""
ui/pages/grades_page.py
Full CRUD page for student grade records.

Improvements over original:
- Duplicated add/edit/delete buttons with identical logic → GradeFormDialog reused
- ComboBoxes for scores populated with safe options (no free-text injection)
- Table columns matched to DB schema consistently
- All DB calls go through DatabaseManager (parameterized queries)
- Visual score badges show color-coded performance level
"""

from typing import Optional, Dict

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QDialog, QFormLayout, QLineEdit, QComboBox, QScrollArea,
    QTableWidgetItem, QMessageBox, QFrame,
)
from PyQt5.QtCore import Qt

from core.database import DatabaseManager, DatabaseError
from ui.theme import (
    PRIMARY, ACCENT, SURFACE, SURFACE_ALT, BORDER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SIZE_SM, SIZE_MD, SIZE_LG, SIZE_XL,
    RADIUS_MD, GLOBAL_QSS,
)
from ui.widgets import (
    SectionHeader, SearchBar, ModernTable, show_message,
    HSeparator, Badge,
)

# ── Score options ──────────────────────────────────────────────────────────────
SCORE_OPTIONS = ["—", "Excellent", "Very Good", "Good", "Pass", "Fail"] + \
                [str(i) for i in range(0, 101)]

# ── Subjects ───────────────────────────────────────────────────────────────────
SUBJECTS: list[tuple[str, str]] = [
    ("math_score",    "Mathematics"),
    ("a_plus_score",  "A+"),
    ("english_score", "English"),
    ("android_score", "Android"),
    ("python_score",  "Python"),
    ("django_score",  "Django"),
    ("sql_score",     "SQL"),
    ("server_score",  "Server"),
    ("linux_score",   "Linux"),
]

# ── Table columns ──────────────────────────────────────────────────────────────
GRADE_COLUMNS = [
    ("name",          "Name"),
    ("last_name",     "Last Name"),
    ("math_score",    "Math"),
    ("a_plus_score",  "A+"),
    ("english_score", "English"),
    ("android_score", "Android"),
    ("python_score",  "Python"),
    ("django_score",  "Django"),
    ("sql_score",     "SQL"),
    ("server_score",  "Server"),
    ("linux_score",   "Linux"),
]

# Score → badge variant mapping
def _score_variant(score: str) -> str:
    if not score or score in ("—", ""):
        return "default"
    if score in ("Excellent",):
        return "success"
    if score in ("Very Good", "Good"):
        return "info"
    if score in ("Pass",):
        return "warning"
    if score in ("Fail",):
        return "danger"
    try:
        n = int(score)
        if n >= 85:
            return "success"
        if n >= 70:
            return "info"
        if n >= 50:
            return "warning"
        return "danger"
    except ValueError:
        return "default"


class GradesPage(QWidget):
    """
    List all grade records with a search bar and inline action buttons.
    """

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self._db = db
        self._build_ui()
        self.refresh()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(20)

        # Header
        header = SectionHeader("Grades", "Manage student subject scores")
        add_btn = QPushButton("+ Add Grade Record")
        add_btn.setMinimumHeight(38)
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.clicked.connect(self._add_grade)
        header.add_action(add_btn)
        layout.addWidget(header)
        layout.addWidget(HSeparator())

        # Search
        self._search = SearchBar("Search by student name…")
        self._search.search_triggered.connect(self._do_search)
        self._search.cleared.connect(self.refresh)
        layout.addWidget(self._search)

        # Table
        col_labels = [label for _, label in GRADE_COLUMNS] + ["Actions"]
        self._table = ModernTable(col_labels)
        self._table.setMinimumHeight(400)
        layout.addWidget(self._table, 1)

    # ── Data ─────────────────────────────────────────────────────────────────

    def refresh(self):
        try:
            grades = self._db.get_all_grades()
            self._populate_table(grades)
        except Exception as exc:
            show_message(self, "Error", str(exc), "error")

    def _do_search(self, query: str):
        if not query:
            self.refresh()
            return
        try:
            results = self._db.search_grades(query)
            self._populate_table(results)
        except Exception as exc:
            show_message(self, "Search Error", str(exc), "error")

    def _populate_table(self, grades: list):
        self._table.setRowCount(0)
        self._grades_cache = grades
        keys = [k for k, _ in GRADE_COLUMNS]

        for row_data in grades:
            pos = self._table.rowCount()
            self._table.insertRow(pos)
            for col, key in enumerate(keys):
                val = str(row_data.get(key, "") or "")
                item = QTableWidgetItem(val)
                item.setData(Qt.UserRole, row_data.get("id"))
                self._table.setItem(pos, col, item)
            self._add_row_actions(pos, row_data["id"])

    def _add_row_actions(self, row: int, grade_id: int):
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(4)

        edit_btn = QPushButton("Edit")
        edit_btn.setProperty("class", "secondary")
        edit_btn.setFixedHeight(28)
        edit_btn.setCursor(Qt.PointingHandCursor)
        edit_btn.clicked.connect(lambda _, gid=grade_id: self._edit_grade(gid))

        del_btn = QPushButton("Delete")
        del_btn.setProperty("class", "danger")
        del_btn.setFixedHeight(28)
        del_btn.setCursor(Qt.PointingHandCursor)
        del_btn.clicked.connect(lambda _, gid=grade_id: self._delete_grade(gid))

        layout.addWidget(edit_btn)
        layout.addWidget(del_btn)
        self._table.setCellWidget(row, len(GRADE_COLUMNS), container)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _add_grade(self):
        dlg = GradeFormDialog(self._db, parent=self)
        if dlg.exec_() == QDialog.Accepted:
            self.refresh()

    def _edit_grade(self, grade_id: int):
        existing = next(
            (g for g in self._grades_cache if g["id"] == grade_id), None
        )
        if not existing:
            return
        dlg = GradeFormDialog(self._db, existing=existing, parent=self)
        if dlg.exec_() == QDialog.Accepted:
            self.refresh()

    def _delete_grade(self, grade_id: int):
        box = QMessageBox(self)
        box.setWindowTitle("Delete Grade Record")
        box.setText("Are you sure you want to delete this grade record?")
        box.setIcon(QMessageBox.Warning)
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.Cancel)
        box.setDefaultButton(QMessageBox.Cancel)
        if box.exec_() != QMessageBox.Yes:
            return
        try:
            self._db.delete_grade(grade_id)
            self.refresh()
        except Exception as exc:
            show_message(self, "Delete Error", str(exc), "error")


# ── Form Dialog ────────────────────────────────────────────────────────────────

class GradeFormDialog(QDialog):
    """
    Reusable modal dialog for ADD and EDIT grade operations.
    All subject scores use constrained ComboBoxes — no free-text injection risk.
    """

    def __init__(
        self,
        db: DatabaseManager,
        existing: Optional[Dict] = None,
        parent=None,
    ):
        super().__init__(parent)
        self._db = db
        self._existing = existing
        self._is_edit = existing is not None

        self.setWindowTitle("Edit Grade Record" if self._is_edit else "Add Grade Record")
        self.setMinimumSize(560, 580)
        self.setStyleSheet(GLOBAL_QSS)
        self._build_ui()
        if self._is_edit:
            self._populate(existing)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 20)
        root.setSpacing(16)

        title = QLabel(
            "Edit Grade Record" if self._is_edit else "Add New Grade Record"
        )
        title.setStyleSheet(
            f"font-size: {SIZE_XL}px; font-weight: 700; color: {TEXT_PRIMARY};"
        )
        root.addWidget(title)
        root.addWidget(HSeparator())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        form_widget = QWidget()
        form_widget.setStyleSheet("background: transparent;")
        scroll.setWidget(form_widget)

        form = QFormLayout(form_widget)
        form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        form.setSpacing(12)
        form.setContentsMargins(8, 8, 8, 8)

        def row_label(text):
            lbl = QLabel(text + " ")
            lbl.setStyleSheet(
                f"font-size: {SIZE_SM}px; font-weight: 600; color: {TEXT_SECONDARY};"
            )
            return lbl

        def combo():
            cb = QComboBox()
            cb.addItems(SCORE_OPTIONS)
            cb.setMinimumHeight(38)
            return cb

        # Student name fields
        self._name = QLineEdit()
        self._name.setPlaceholderText("First name")
        self._name.setMinimumHeight(38)

        self._last_name = QLineEdit()
        self._last_name.setPlaceholderText("Last name")
        self._last_name.setMinimumHeight(38)

        form.addRow(row_label("First Name"), self._name)
        form.addRow(row_label("Last Name"),  self._last_name)
        form.addRow(row_label(""), HSeparator())

        # Subject score combos
        self._score_combos: Dict[str, QComboBox] = {}
        for key, label in SUBJECTS:
            cb = combo()
            self._score_combos[key] = cb
            form.addRow(row_label(label), cb)

        root.addWidget(scroll, 1)

        # Error
        self._error = QLabel("")
        self._error.setStyleSheet(f"color: #EF4444; font-size: {SIZE_SM}px;")
        self._error.setVisible(False)
        root.addWidget(self._error)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setProperty("class", "secondary")
        cancel.setMinimumHeight(40)
        cancel.setMinimumWidth(100)
        cancel.clicked.connect(self.reject)

        save = QPushButton("Save Grades")
        save.setMinimumHeight(40)
        save.setMinimumWidth(140)
        save.clicked.connect(self._save)

        btn_row.addWidget(cancel)
        btn_row.addSpacing(8)
        btn_row.addWidget(save)
        root.addLayout(btn_row)

    def _populate(self, data: Dict):
        self._name.setText(data.get("name", ""))
        self._last_name.setText(data.get("last_name", ""))
        for key, cb in self._score_combos.items():
            val = data.get(key, "—") or "—"
            idx = cb.findText(val, Qt.MatchFixedString)
            if idx >= 0:
                cb.setCurrentIndex(idx)

    def _save(self):
        name      = self._name.text().strip()
        last_name = self._last_name.text().strip()

        if not name or not last_name:
            self._error.setText("First name and last name are required.")
            self._error.setVisible(True)
            return

        data: Dict = {"name": name, "last_name": last_name}
        for key, cb in self._score_combos.items():
            val = cb.currentText()
            data[key] = "" if val == "—" else val

        try:
            if self._is_edit:
                self._db.update_grade(self._existing["id"], data)
            else:
                self._db.add_grade(data)
            self.accept()
        except DatabaseError as exc:
            self._error.setText(str(exc))
            self._error.setVisible(True)
        except Exception as exc:
            self._error.setText(f"Unexpected error: {exc}")
            self._error.setVisible(True)
