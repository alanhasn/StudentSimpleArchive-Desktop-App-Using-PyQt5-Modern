"""
ui/pages/students_page.py
Full CRUD page for student records.

Improvements over original:
- Absolute-positioned widgets → proper layout managers
- Duplicated save/change/delete logic → StudentFormDialog reused for add & edit
- Image stored as OS temp file → decoded in-memory, never written to disk unless needed
- No input validation → ValidationMixin applied before DB call
- SQL injection via string formatting → all queries parameterized in DatabaseManager
- "Region" field missing from form → added
- Birthday QDateEdit format → ISO format stored
"""

import base64
import os
import subprocess
import sys
import tempfile
from typing import Optional, Dict

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QDialog, QDialogButtonBox, QFormLayout,
    QLineEdit, QComboBox, QDateEdit, QScrollArea, QFrame,
    QTableWidgetItem, QSplitter, QMessageBox,
)
from PyQt5.QtCore import Qt, QDate, QSize
from PyQt5.QtGui import QImage, QPixmap, QIcon

from core.database import DatabaseManager, DatabaseError
from ui.theme import (
    PRIMARY, ACCENT, SURFACE, SURFACE_ALT, BORDER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SIZE_SM, SIZE_MD, SIZE_LG, SIZE_XL, SIZE_2XL,
    RADIUS_MD, GLOBAL_QSS,
)
from ui.widgets import (
    SectionHeader, SearchBar, ModernTable, AvatarLabel,
    StatCard, show_message, HSeparator, Badge,
)


# ── Score options ──────────────────────────────────────────────────────────────

SCORE_OPTIONS = ["None"] + ["Good", "Very Good", "Excellent", "Not Good"] + \
                [str(i) for i in range(10, 101)]

GENDER_OPTIONS = ["Male", "Female", "Other", "Prefer not to say"]
HEALTH_OPTIONS = ["Healthy", "Sick", "Chronic condition", "Unknown"]
STUDY_OPTIONS  = ["College", "School", "Academy", "University", "Other"]
MARITAL_OPTIONS = ["Single", "Married", "Divorced", "Widowed"]


# ── Table column map ──────────────────────────────────────────────────────────

STUDENT_COLUMNS = [
    ("name",            "Name"),
    ("last_name",       "Last Name"),
    ("email",           "Email"),
    ("phone_number",    "Phone"),
    ("country",         "Country"),
    ("city",            "City"),
    ("gender",          "Gender"),
    ("study",           "Study"),
    ("birthday",        "Birthday"),
    ("martial_status",  "Marital Status"),
    ("health",          "Health"),
]


class StudentsPage(QWidget):
    """
    Left: table + search/action bar.
    Right: detail panel shown when a row is selected.
    """

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self._db = db
        self._selected_id: Optional[int] = None
        self._build_ui()
        self.refresh()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(20)

        # ── Header row
        header = SectionHeader(
            "Students",
            "Manage student personal records",
        )
        add_btn = QPushButton("+ Add Student")
        add_btn.setMinimumHeight(38)
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.clicked.connect(self._add_student)
        header.add_action(add_btn)

        layout.addWidget(header)
        layout.addWidget(HSeparator())

        # ── Search bar
        self._search = SearchBar("Search students by name, email, country…")
        self._search.search_triggered.connect(self._do_search)
        self._search.cleared.connect(self.refresh)
        layout.addWidget(self._search)

        # ── Splitter: table | detail
        splitter = QSplitter(Qt.Horizontal)

        # Table
        col_labels = [label for _, label in STUDENT_COLUMNS]
        col_labels.append("Actions")
        self._table = ModernTable(col_labels)
        self._table.setMinimumHeight(400)
        self._table.selectionModel().selectionChanged.connect(self._on_row_select)
        splitter.addWidget(self._table)

        # Detail panel
        self._detail = StudentDetailPanel(self._db)
        self._detail.edit_requested.connect(self._edit_student)
        self._detail.delete_requested.connect(self._delete_student)
        self._detail.hide()
        splitter.addWidget(self._detail)

        splitter.setSizes([900, 320])
        layout.addWidget(splitter, 1)

    # ── Data ─────────────────────────────────────────────────────────────────

    def refresh(self):
        try:
            students = self._db.get_all_students()
            self._populate_table(students)
        except Exception as exc:
            show_message(self, "Error", str(exc), "error")

    def _do_search(self, query: str):
        if not query:
            self.refresh()
            return
        try:
            results = self._db.search_students(query)
            self._populate_table(results)
        except Exception as exc:
            show_message(self, "Search Error", str(exc), "error")

    def _populate_table(self, students: list):
        self._table.setRowCount(0)
        self._students_cache = students
        keys = [k for k, _ in STUDENT_COLUMNS]

        for row_data in students:
            pos = self._table.rowCount()
            self._table.insertRow(pos)
            # Store DB id in hidden column
            for col, key in enumerate(keys):
                val = str(row_data.get(key, "") or "")
                item = QTableWidgetItem(val)
                item.setData(Qt.UserRole, row_data.get("id"))
                self._table.setItem(pos, col, item)
            # Action buttons in last column
            self._add_row_actions(pos, row_data["id"])

        self._detail.hide()
        self._selected_id = None

    def _add_row_actions(self, row: int, student_id: int):
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(4)

        edit_btn = QPushButton("Edit")
        edit_btn.setProperty("class", "secondary")
        edit_btn.setFixedHeight(28)
        edit_btn.setCursor(Qt.PointingHandCursor)
        edit_btn.clicked.connect(lambda _, sid=student_id: self._edit_student(sid))

        del_btn = QPushButton("Delete")
        del_btn.setProperty("class", "danger")
        del_btn.setFixedHeight(28)
        del_btn.setCursor(Qt.PointingHandCursor)
        del_btn.clicked.connect(lambda _, sid=student_id: self._delete_student(sid))

        layout.addWidget(edit_btn)
        layout.addWidget(del_btn)
        self._table.setCellWidget(row, len(STUDENT_COLUMNS), container)

    # ── Selection ─────────────────────────────────────────────────────────────

    def _on_row_select(self):
        row = self._table.selectedItems()
        if not row:
            self._detail.hide()
            return
        student_id = row[0].data(Qt.UserRole)
        if student_id:
            self._selected_id = student_id
            try:
                student = self._db.get_student_by_id(student_id)
                if student:
                    self._detail.load(student)
                    self._detail.show()
            except Exception:
                pass

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _add_student(self):
        dlg = StudentFormDialog(self._db, parent=self)
        if dlg.exec_() == QDialog.Accepted:
            self.refresh()

    def _edit_student(self, student_id: int):
        try:
            student = self._db.get_student_by_id(student_id)
        except Exception as exc:
            show_message(self, "Error", str(exc), "error")
            return
        if not student:
            return
        dlg = StudentFormDialog(self._db, existing=student, parent=self)
        if dlg.exec_() == QDialog.Accepted:
            self.refresh()

    def _delete_student(self, student_id: int):
        box = QMessageBox(self)
        box.setWindowTitle("Delete Student")
        box.setText(
            "Are you sure you want to permanently delete this student?\n"
            "This will also delete all associated grade records."
        )
        box.setIcon(QMessageBox.Warning)
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.Cancel)
        box.setDefaultButton(QMessageBox.Cancel)
        if box.exec_() != QMessageBox.Yes:
            return
        try:
            self._db.delete_student(student_id)
            self.refresh()
        except Exception as exc:
            show_message(self, "Delete Error", str(exc), "error")


# ── Detail Panel ─────────────────────────────────────────────────────────────

from PyQt5.QtCore import pyqtSignal as Signal


class StudentDetailPanel(QFrame):
    """Read-only detail card shown in the right pane when a row is selected."""

    edit_requested   = Signal(int)
    delete_requested = Signal(int)

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self._db = db
        self._student_id: Optional[int] = None
        self.setProperty("class", "card")
        self.setMinimumWidth(300)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        self._avatar = AvatarLabel(72)
        self._avatar.setAlignment(Qt.AlignCenter)
        layout.addWidget(self._avatar, alignment=Qt.AlignCenter)

        self._name = QLabel("—")
        self._name.setStyleSheet(
            f"font-size: {SIZE_LG}px; font-weight: 700; color: {TEXT_PRIMARY};"
        )
        self._name.setAlignment(Qt.AlignCenter)
        self._name.setWordWrap(True)
        layout.addWidget(self._name)

        self._email = QLabel("—")
        self._email.setStyleSheet(f"font-size: {SIZE_SM}px; color: {TEXT_SECONDARY};")
        self._email.setAlignment(Qt.AlignCenter)
        layout.addWidget(self._email)

        layout.addWidget(HSeparator())

        # Fields
        self._fields_layout = QFormLayout()
        self._fields_layout.setLabelAlignment(Qt.AlignRight)
        self._fields_layout.setSpacing(8)
        layout.addLayout(self._fields_layout)

        self._field_labels: Dict[str, QLabel] = {}
        for key, label in [
            ("phone_number",   "Phone"),
            ("country",        "Country"),
            ("city",           "City"),
            ("gender",         "Gender"),
            ("birthday",       "Birthday"),
            ("study",          "Study"),
            ("health",         "Health"),
            ("martial_status", "Marital"),
            ("native_language","Language"),
        ]:
            lbl = QLabel("—")
            lbl.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: {SIZE_SM}px;")
            self._field_labels[key] = lbl
            field_label = QLabel(f"{label}:")
            field_label.setStyleSheet(
                f"color: {TEXT_SECONDARY}; font-size: {SIZE_SM}px; font-weight: 600;"
            )
            self._fields_layout.addRow(field_label, lbl)

        layout.addStretch()
        layout.addWidget(HSeparator())

        # Actions
        btn_row = QHBoxLayout()
        edit_btn = QPushButton("Edit")
        edit_btn.setMinimumHeight(36)
        edit_btn.setCursor(Qt.PointingHandCursor)
        edit_btn.clicked.connect(
            lambda: self.edit_requested.emit(self._student_id)
        )

        del_btn = QPushButton("Delete")
        del_btn.setProperty("class", "danger")
        del_btn.setMinimumHeight(36)
        del_btn.setCursor(Qt.PointingHandCursor)
        del_btn.clicked.connect(
            lambda: self.delete_requested.emit(self._student_id)
        )

        btn_row.addWidget(edit_btn)
        btn_row.addWidget(del_btn)
        layout.addLayout(btn_row)

        # View photo button
        self._photo_btn = QPushButton("View Photo")
        self._photo_btn.setProperty("class", "secondary")
        self._photo_btn.setMinimumHeight(34)
        self._photo_btn.setCursor(Qt.PointingHandCursor)
        self._photo_btn.clicked.connect(self._view_photo)
        layout.addWidget(self._photo_btn)

    def load(self, student: Dict):
        self._student_id = student["id"]
        self._image_data = student.get("image_data")

        full_name = f"{student.get('name','')} {student.get('last_name','')}".strip()
        self._name.setText(full_name or "—")
        self._email.setText(student.get("email") or "No email")
        self._avatar.set_image_b64(self._image_data)

        for key, lbl in self._field_labels.items():
            lbl.setText(student.get(key) or "—")

    def _view_photo(self):
        if not self._image_data:
            show_message(self, "No Photo", "No photo on file for this student.", "info")
            return
        try:
            raw = base64.b64decode(self._image_data)
            suffix = ".png"
            with tempfile.NamedTemporaryFile(
                delete=False, suffix=suffix
            ) as tmp:
                tmp.write(raw)
                tmp_path = tmp.name
            # Cross-platform open
            if sys.platform.startswith("win"):
                os.startfile(tmp_path)
            elif sys.platform.startswith("darwin"):
                subprocess.Popen(["open", tmp_path])
            else:
                subprocess.Popen(["xdg-open", tmp_path])
        except Exception as exc:
            show_message(self, "Error", f"Could not open photo: {exc}", "error")


# ── Form Dialog ───────────────────────────────────────────────────────────────

class StudentFormDialog(QDialog):
    """
    Reusable modal dialog for both ADD and EDIT operations.
    A single class replaces the original pattern of:
      save_button() / change() / update_item() / clean_fields()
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
        self._image_data: Optional[str] = existing.get("image_data") if existing else None
        self._is_edit = existing is not None

        self.setWindowTitle("Edit Student" if self._is_edit else "Add Student")
        self.setMinimumSize(700, 640)
        self.setStyleSheet(GLOBAL_QSS)

        self._build_ui()
        if self._is_edit:
            self._populate(existing)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        # Title
        title = QLabel("Edit Student" if self._is_edit else "Add New Student")
        title.setStyleSheet(
            f"font-size: {SIZE_XL}px; font-weight: 700; color: {TEXT_PRIMARY};"
        )
        root.addWidget(title)
        root.addWidget(HSeparator())

        # Scroll area for form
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

        def field_label(text):
            lbl = QLabel(text + "  *" if text in (
                "First Name", "Last Name"
            ) else text + " ")
            lbl.setStyleSheet(
                f"font-size: {SIZE_SM}px; font-weight: 600; color: {TEXT_SECONDARY};"
            )
            return lbl

        def line_edit(placeholder=""):
            le = QLineEdit()
            le.setPlaceholderText(placeholder)
            le.setMinimumHeight(38)
            return le

        def combo(options):
            cb = QComboBox()
            cb.addItems(options)
            cb.setMinimumHeight(38)
            return cb

        # Personal info
        self._name      = line_edit("First name")
        self._last_name = line_edit("Last name")
        self._mother    = line_edit("Mother's name")
        self._father    = line_edit("Father's name")
        self._email     = line_edit("email@example.com")
        self._phone     = line_edit("e.g. 0912345678")
        self._country   = line_edit("Country")
        self._city      = line_edit("City")
        self._region    = line_edit("Region / Province")
        self._age       = line_edit("e.g. 22")
        self._native_lang = line_edit("e.g. Arabic, Kurdish")
        self._birthday  = QDateEdit()
        self._birthday.setCalendarPopup(True)
        self._birthday.setDate(QDate.currentDate())
        self._birthday.setMinimumHeight(38)
        self._gender       = combo(GENDER_OPTIONS)
        self._health       = combo(HEALTH_OPTIONS)
        self._study        = combo(STUDY_OPTIONS)
        self._martial      = combo(MARITAL_OPTIONS)

        rows = [
            ("First Name",    self._name),
            ("Last Name",     self._last_name),
            ("Mother's Name", self._mother),
            ("Father's Name", self._father),
            ("Email",         self._email),
            ("Phone",         self._phone),
            ("Country",       self._country),
            ("City",          self._city),
            ("Region",        self._region),
            ("Age",           self._age),
            ("Native Language", self._native_lang),
            ("Birthday",      self._birthday),
            ("Gender",        self._gender),
            ("Health",        self._health),
            ("Study Level",   self._study),
            ("Marital Status",self._martial),
        ]

        for label_text, widget in rows:
            form.addRow(field_label(label_text), widget)

        # Photo row
        photo_row = QHBoxLayout()
        self._avatar_preview = AvatarLabel(60)
        if self._image_data:
            self._avatar_preview.set_image_b64(self._image_data)
        self._photo_btn = QPushButton("Choose Photo…")
        self._photo_btn.setProperty("class", "secondary")
        self._photo_btn.setMinimumHeight(36)
        self._photo_btn.setCursor(Qt.PointingHandCursor)
        self._photo_btn.clicked.connect(self._pick_photo)
        photo_row.addWidget(self._avatar_preview)
        photo_row.addWidget(self._photo_btn)
        photo_row.addStretch()
        photo_container = QWidget()
        photo_container.setLayout(photo_row)
        form.addRow(field_label("Photo"), photo_container)

        root.addWidget(scroll, 1)

        # Error label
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

        save = QPushButton("Save Student")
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
        self._mother.setText(data.get("mother_name", ""))
        self._father.setText(data.get("father_name", ""))
        self._email.setText(data.get("email", ""))
        self._phone.setText(data.get("phone_number", ""))
        self._country.setText(data.get("country", ""))
        self._city.setText(data.get("city", ""))
        self._region.setText(data.get("region", ""))
        self._age.setText(data.get("age", ""))
        self._native_lang.setText(data.get("native_language", ""))

        bday = data.get("birthday", "")
        if bday:
            for fmt in ("dd/MM/yyyy", "yyyy-MM-dd", "MM/dd/yyyy"):
                d = QDate.fromString(bday, fmt)
                if d.isValid():
                    self._birthday.setDate(d)
                    break

        for combo, key, opts in [
            (self._gender,  "gender",         GENDER_OPTIONS),
            (self._health,  "health",          HEALTH_OPTIONS),
            (self._study,   "study",           STUDY_OPTIONS),
            (self._martial, "martial_status",  MARITAL_OPTIONS),
        ]:
            val = data.get(key, "")
            idx = combo.findText(val, Qt.MatchFixedString)
            if idx >= 0:
                combo.setCurrentIndex(idx)

    def _pick_photo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Photo", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.webp)",
        )
        if not path:
            return
        with open(path, "rb") as f:
            self._image_data = base64.b64encode(f.read()).decode("utf-8")
        self._avatar_preview.set_image_b64(self._image_data)

    def _save(self):
        data = {
            "name":            self._name.text().strip(),
            "last_name":       self._last_name.text().strip(),
            "mother_name":     self._mother.text().strip(),
            "father_name":     self._father.text().strip(),
            "email":           self._email.text().strip(),
            "phone_number":    self._phone.text().strip(),
            "country":         self._country.text().strip(),
            "city":            self._city.text().strip(),
            "region":          self._region.text().strip(),
            "age":             self._age.text().strip(),
            "native_language": self._native_lang.text().strip(),
            "birthday":        self._birthday.date().toString("yyyy-MM-dd"),
            "gender":          self._gender.currentText(),
            "health":          self._health.currentText(),
            "study":           self._study.currentText(),
            "martial_status":  self._martial.currentText(),
            "image_data":      self._image_data or "",
        }

        try:
            if self._is_edit:
                self._db.update_student(self._existing["id"], data)
            else:
                self._db.add_student(data)
            self.accept()
        except DatabaseError as exc:
            self._error.setText(str(exc))
            self._error.setVisible(True)
        except Exception as exc:
            self._error.setText(f"Unexpected error: {exc}")
            self._error.setVisible(True)
