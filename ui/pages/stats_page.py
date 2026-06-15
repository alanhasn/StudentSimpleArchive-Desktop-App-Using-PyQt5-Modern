"""
ui/pages/stats_page.py
Analytics dashboard showing aggregate metrics.

New in v3: this page didn't exist in the original.
It aggregates student and grade data from the DB and displays:
  - Summary stat cards (totals)
  - Country distribution breakdown
  - Subject score distribution breakdown
  - Gender distribution
"""

from collections import Counter
from typing import Dict, List

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QGridLayout, QScrollArea, QPushButton,
    QProgressBar,
)
from PyQt5.QtCore import Qt

from core.database import DatabaseManager
from ui.theme import (
    PRIMARY, ACCENT, SUCCESS, WARNING, DANGER,
    SURFACE, SURFACE_ALT, BORDER, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SIZE_SM, SIZE_MD, SIZE_LG, SIZE_XL, SIZE_2XL,
    RADIUS_MD, RADIUS_LG,
)
from ui.widgets import SectionHeader, StatCard, HSeparator, show_message


class StatsPage(QWidget):
    """Read-only analytics dashboard."""

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self._db = db
        self._build_ui()
        self.refresh()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(28, 24, 28, 24)
        outer.setSpacing(20)

        # Header
        header = SectionHeader("Statistics", "Overview of all records")
        refresh_btn = QPushButton("↺  Refresh")
        refresh_btn.setProperty("class", "secondary")
        refresh_btn.setMinimumHeight(36)
        refresh_btn.setCursor(Qt.PointingHandCursor)
        refresh_btn.clicked.connect(self.refresh)
        header.add_action(refresh_btn)
        outer.addWidget(header)
        outer.addWidget(HSeparator())

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        self._content_layout = QVBoxLayout(content)
        self._content_layout.setContentsMargins(0, 0, 16, 16)
        self._content_layout.setSpacing(24)
        scroll.setWidget(content)
        outer.addWidget(scroll, 1)

    # ── Refresh ───────────────────────────────────────────────────────────────

    def refresh(self):
        # Clear existing content
        while self._content_layout.count():
            item = self._content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        try:
            students = self._db.get_all_students()
            grades   = self._db.get_all_grades()
            stats    = self._db.get_stats()
        except Exception as exc:
            show_message(self, "Error", str(exc), "error")
            return

        self._build_summary_cards(stats)
        self._build_country_breakdown(students)
        self._build_gender_breakdown(students)
        self._build_subject_breakdown(grades)
        self._build_top_students(grades)
        self._content_layout.addStretch()

    # ── Sections ──────────────────────────────────────────────────────────────

    def _build_summary_cards(self, stats: Dict):
        section = self._section_label("Summary")
        self._content_layout.addWidget(section)

        row = QHBoxLayout()
        row.setSpacing(16)

        cards = [
            StatCard("Total Students",      str(stats["students"]), ACCENT),
            StatCard("Grade Records",        str(stats["grades"]),   SUCCESS),
            StatCard("Countries Represented",str(stats["countries"]),WARNING),
        ]
        for card in cards:
            card.setMinimumHeight(110)
            row.addWidget(card)

        wrapper = QWidget()
        wrapper.setLayout(row)
        self._content_layout.addWidget(wrapper)

    def _build_country_breakdown(self, students: List[Dict]):
        if not students:
            return
        section = self._section_label("Students by Country")
        self._content_layout.addWidget(section)

        counter = Counter(
            s.get("country", "Unknown") or "Unknown" for s in students
        )
        total = len(students)
        self._content_layout.addWidget(
            self._bar_chart(counter, total, ACCENT)
        )

    def _build_gender_breakdown(self, students: List[Dict]):
        if not students:
            return
        section = self._section_label("Students by Gender")
        self._content_layout.addWidget(section)

        counter = Counter(
            s.get("gender", "Unknown") or "Unknown" for s in students
        )
        total = len(students)
        colors = {
            "Male":   ACCENT,
            "Female": SUCCESS,
        }
        self._content_layout.addWidget(
            self._bar_chart(counter, total, ACCENT, colors=colors)
        )

    def _build_subject_breakdown(self, grades: List[Dict]):
        if not grades:
            return
        section = self._section_label("Grade Distribution by Subject")
        self._content_layout.addWidget(section)

        from ui.pages.grades_page import SUBJECTS
        card = self._card()
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 16, 20, 16)
        card_layout.setSpacing(12)

        for key, label in SUBJECTS:
            scores = [g.get(key, "") or "" for g in grades if g.get(key)]
            if not scores:
                continue
            # Compute avg numeric score if possible
            nums = []
            for s in scores:
                try:
                    nums.append(int(s))
                except ValueError:
                    pass

            row = QHBoxLayout()
            lbl = QLabel(label)
            lbl.setFixedWidth(100)
            lbl.setStyleSheet(
                f"font-size: {SIZE_SM}px; font-weight: 600; color: {TEXT_SECONDARY};"
            )
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setTextVisible(False)
            bar.setFixedHeight(8)

            if nums:
                avg = int(sum(nums) / len(nums))
                bar.setValue(avg)
                color = SUCCESS if avg >= 75 else WARNING if avg >= 50 else DANGER
                bar.setStyleSheet(
                    f"""
                    QProgressBar {{
                        background: {SURFACE_ALT};
                        border-radius: 4px;
                        border: none;
                    }}
                    QProgressBar::chunk {{
                        background: {color};
                        border-radius: 4px;
                    }}
                    """
                )
                val_lbl = QLabel(f"{avg}%")
            else:
                bar.setValue(len(scores))
                bar.setRange(0, len(grades))
                bar.setStyleSheet(
                    f"""
                    QProgressBar {{
                        background: {SURFACE_ALT}; border-radius: 4px; border: none;
                    }}
                    QProgressBar::chunk {{
                        background: {ACCENT}; border-radius: 4px;
                    }}
                    """
                )
                val_lbl = QLabel(f"{len(scores)} records")

            val_lbl.setFixedWidth(80)
            val_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            val_lbl.setStyleSheet(
                f"font-size: {SIZE_SM}px; color: {TEXT_MUTED};"
            )

            row.addWidget(lbl)
            row.addWidget(bar, 1)
            row.addWidget(val_lbl)
            card_layout.addLayout(row)

        self._content_layout.addWidget(card)

    def _build_top_students(self, grades: List[Dict]):
        if not grades:
            return

        # Compute numeric average per student
        scored = []
        for g in grades:
            nums = []
            for key, _ in [
                ("math_score", ""), ("english_score", ""),
                ("python_score", ""), ("django_score", ""),
            ]:
                val = g.get(key, "") or ""
                try:
                    nums.append(int(val))
                except ValueError:
                    pass
            if nums:
                avg = sum(nums) / len(nums)
                name = f"{g.get('name', '')} {g.get('last_name', '')}".strip()
                scored.append((name, avg))

        if not scored:
            return

        scored.sort(key=lambda x: x[1], reverse=True)
        top = scored[:5]

        section = self._section_label("Top 5 Students (by avg numeric score)")
        self._content_layout.addWidget(section)

        card = self._card()
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 16, 20, 16)
        card_layout.setSpacing(10)

        medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
        for rank, (name, avg) in enumerate(top):
            row = QHBoxLayout()
            medal = QLabel(medals[rank] if rank < len(medals) else f"{rank+1}.")
            medal.setFixedWidth(32)
            medal.setStyleSheet("font-size: 18px;")
            name_lbl = QLabel(name or "Unknown")
            name_lbl.setStyleSheet(
                f"font-size: {SIZE_MD}px; font-weight: 600; color: {TEXT_PRIMARY};"
            )
            score_lbl = QLabel(f"{avg:.1f}")
            score_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            score_lbl.setStyleSheet(
                f"font-size: {SIZE_MD}px; font-weight: 700; color: {ACCENT};"
            )
            row.addWidget(medal)
            row.addWidget(name_lbl, 1)
            row.addWidget(score_lbl)
            card_layout.addLayout(row)

        self._content_layout.addWidget(card)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _section_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet(
            f"font-size: {SIZE_LG}px; font-weight: 700; color: {TEXT_PRIMARY};"
            f" padding-bottom: 4px;"
        )
        return lbl

    def _card(self) -> QFrame:
        frame = QFrame()
        frame.setProperty("class", "card")
        frame.setStyleSheet(
            f"background: #FFFFFF; border: 1px solid {BORDER};"
            f" border-radius: {RADIUS_LG};"
        )
        return frame

    def _bar_chart(
        self,
        counter: Counter,
        total: int,
        default_color: str,
        colors: Dict[str, str] = None,
    ) -> QFrame:
        card = self._card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(10)

        for key, count in counter.most_common(10):
            pct = int((count / total) * 100) if total else 0
            row = QHBoxLayout()

            key_lbl = QLabel(str(key))
            key_lbl.setFixedWidth(140)
            key_lbl.setStyleSheet(
                f"font-size: {SIZE_SM}px; color: {TEXT_SECONDARY}; font-weight: 500;"
            )

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(pct)
            bar.setTextVisible(False)
            bar.setFixedHeight(8)
            color = (colors or {}).get(key, default_color)
            bar.setStyleSheet(
                f"""
                QProgressBar {{
                    background: {SURFACE_ALT};
                    border-radius: 4px; border: none;
                }}
                QProgressBar::chunk {{
                    background: {color};
                    border-radius: 4px;
                }}
                """
            )

            count_lbl = QLabel(f"{count} ({pct}%)")
            count_lbl.setFixedWidth(80)
            count_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            count_lbl.setStyleSheet(
                f"font-size: {SIZE_SM}px; color: {TEXT_MUTED};"
            )

            row.addWidget(key_lbl)
            row.addWidget(bar, 1)
            row.addWidget(count_lbl)
            layout.addLayout(row)

        return card
