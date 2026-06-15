"""
ui/theme.py
Centralized design system for Student Archive.

Single source of truth for all colors, fonts, spacing, and stylesheet strings.
Changing a token here updates the entire application.
"""

# ── Palette ─────────────────────────────────────────────────────────────────
# Inspired by a clean, professional data-management aesthetic.
# Deep navy primary + electric teal accent + warm neutral surfaces.

PRIMARY       = "#0F172A"   # deep navy  — sidebars, headers
PRIMARY_LIGHT = "#1E293B"   # slightly lighter navy for cards
ACCENT        = "#0EA5E9"   # sky-blue accent  — buttons, highlights
ACCENT_HOVER  = "#0284C7"   # darker accent for hover states
ACCENT_LIGHT  = "#BAE6FD"   # pale accent for badges / chips

SUCCESS       = "#22C55E"
WARNING       = "#F59E0B"
DANGER        = "#EF4444"
DANGER_HOVER  = "#DC2626"

SURFACE       = "#F8FAFC"   # page background
SURFACE_ALT   = "#F1F5F9"   # alternate row, input bg
BORDER        = "#E2E8F0"   # subtle borders
BORDER_FOCUS  = ACCENT

TEXT_PRIMARY   = "#0F172A"
TEXT_SECONDARY = "#64748B"
TEXT_MUTED     = "#94A3B8"
TEXT_ON_ACCENT = "#FFFFFF"
TEXT_ON_DARK   = "#E2E8F0"

# ── Typography ───────────────────────────────────────────────────────────────
FONT_FAMILY   = "Segoe UI"
FONT_MONO     = "Consolas"

SIZE_XS  = 10
SIZE_SM  = 12
SIZE_MD  = 14
SIZE_LG  = 16
SIZE_XL  = 20
SIZE_2XL = 24
SIZE_3XL = 32

# ── Radius / Spacing ─────────────────────────────────────────────────────────
RADIUS_SM = "6px"
RADIUS_MD = "10px"
RADIUS_LG = "16px"
RADIUS_FULL = "9999px"

# ── Global Application Stylesheet ────────────────────────────────────────────

GLOBAL_QSS = f"""
/* ── Reset & Base ─────────────────────────────────────────────────────── */
QWidget {{
    font-family: "{FONT_FAMILY}", "Arial", sans-serif;
    font-size: {SIZE_MD}px;
    color: {TEXT_PRIMARY};
    background-color: {SURFACE};
}}

/* ── QMainWindow ──────────────────────────────────────────────────────── */
QMainWindow {{
    background-color: {SURFACE};
}}

/* ── QDialog ──────────────────────────────────────────────────────────── */
QDialog {{
    background-color: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: {RADIUS_MD};
}}

/* ── Labels ───────────────────────────────────────────────────────────── */
QLabel {{
    background: transparent;
    color: {TEXT_PRIMARY};
}}
QLabel[class="title"] {{
    font-size: {SIZE_2XL}px;
    font-weight: 700;
    color: {PRIMARY};
}}
QLabel[class="subtitle"] {{
    font-size: {SIZE_SM}px;
    color: {TEXT_SECONDARY};
    font-weight: 400;
}}
QLabel[class="field-label"] {{
    font-size: {SIZE_SM}px;
    font-weight: 600;
    color: {TEXT_SECONDARY};
    text-transform: uppercase;
    letter-spacing: 0.5px;
}}
QLabel[class="stat-value"] {{
    font-size: {SIZE_3XL}px;
    font-weight: 700;
    color: {ACCENT};
}}
QLabel[class="stat-label"] {{
    font-size: {SIZE_SM}px;
    color: {TEXT_SECONDARY};
}}
QLabel[class="error"] {{
    color: {DANGER};
    font-size: {SIZE_SM}px;
}}
QLabel[class="success"] {{
    color: {SUCCESS};
    font-size: {SIZE_SM}px;
}}

/* ── QLineEdit ────────────────────────────────────────────────────────── */
QLineEdit {{
    background-color: {SURFACE_ALT};
    border: 1.5px solid {BORDER};
    border-radius: {RADIUS_MD};
    padding: 8px 14px;
    font-size: {SIZE_MD}px;
    color: {TEXT_PRIMARY};
    selection-background-color: {ACCENT_LIGHT};
}}
QLineEdit:focus {{
    border-color: {BORDER_FOCUS};
    background-color: #FFFFFF;
    outline: none;
}}
QLineEdit:disabled {{
    background-color: {BORDER};
    color: {TEXT_MUTED};
}}
QLineEdit[class="search"] {{
    padding-left: 36px;
    border-radius: {RADIUS_FULL};
}}

/* ── QPushButton ──────────────────────────────────────────────────────── */
QPushButton {{
    background-color: {ACCENT};
    color: {TEXT_ON_ACCENT};
    border: none;
    border-radius: {RADIUS_MD};
    padding: 9px 20px;
    font-size: {SIZE_MD}px;
    font-weight: 600;
    min-width: 80px;
}}
QPushButton:hover {{
    background-color: {ACCENT_HOVER};
}}
QPushButton:pressed {{
    background-color: {PRIMARY};
}}
QPushButton:disabled {{
    background-color: {BORDER};
    color: {TEXT_MUTED};
}}
QPushButton[class="secondary"] {{
    background-color: transparent;
    color: {ACCENT};
    border: 1.5px solid {ACCENT};
}}
QPushButton[class="secondary"]:hover {{
    background-color: {ACCENT_LIGHT};
}}
QPushButton[class="danger"] {{
    background-color: {DANGER};
}}
QPushButton[class="danger"]:hover {{
    background-color: {DANGER_HOVER};
}}
QPushButton[class="ghost"] {{
    background-color: transparent;
    color: {TEXT_SECONDARY};
    border: none;
    padding: 6px 12px;
    font-weight: 500;
}}
QPushButton[class="ghost"]:hover {{
    background-color: {SURFACE_ALT};
    color: {TEXT_PRIMARY};
}}
QPushButton[class="icon-btn"] {{
    background-color: transparent;
    border: none;
    border-radius: {RADIUS_FULL};
    padding: 4px;
    min-width: 32px;
    min-height: 32px;
}}
QPushButton[class="icon-btn"]:hover {{
    background-color: {SURFACE_ALT};
}}

/* ── QComboBox ────────────────────────────────────────────────────────── */
QComboBox {{
    background-color: {SURFACE_ALT};
    border: 1.5px solid {BORDER};
    border-radius: {RADIUS_MD};
    padding: 8px 14px;
    font-size: {SIZE_MD}px;
    color: {TEXT_PRIMARY};
    min-width: 120px;
}}
QComboBox:focus {{
    border-color: {BORDER_FOCUS};
}}
QComboBox::drop-down {{
    border: none;
    width: 28px;
    padding-right: 8px;
}}
QComboBox::down-arrow {{
    width: 12px;
    height: 12px;
    border: none;
}}
QComboBox QAbstractItemView {{
    background-color: #FFFFFF;
    border: 1px solid {BORDER};
    border-radius: {RADIUS_MD};
    selection-background-color: {ACCENT_LIGHT};
    selection-color: {TEXT_PRIMARY};
    padding: 4px;
}}

/* ── QDateEdit ────────────────────────────────────────────────────────── */
QDateEdit {{
    background-color: {SURFACE_ALT};
    border: 1.5px solid {BORDER};
    border-radius: {RADIUS_MD};
    padding: 8px 14px;
    font-size: {SIZE_MD}px;
    color: {TEXT_PRIMARY};
}}
QDateEdit:focus {{
    border-color: {BORDER_FOCUS};
}}
QDateEdit::drop-down {{
    border: none;
    width: 28px;
}}

/* ── QTableWidget ─────────────────────────────────────────────────────── */
QTableWidget {{
    background-color: #FFFFFF;
    border: 1px solid {BORDER};
    border-radius: {RADIUS_MD};
    gridline-color: {SURFACE_ALT};
    selection-background-color: {ACCENT_LIGHT};
    selection-color: {TEXT_PRIMARY};
    alternate-background-color: {SURFACE_ALT};
    font-size: {SIZE_SM}px;
}}
QTableWidget::item {{
    padding: 8px 12px;
    border: none;
    color: {TEXT_PRIMARY};
}}
QTableWidget::item:selected {{
    background-color: {ACCENT_LIGHT};
    color: {TEXT_PRIMARY};
}}
QTableWidget::item:hover {{
    background-color: {SURFACE_ALT};
}}
QHeaderView::section {{
    background-color: {PRIMARY};
    color: {TEXT_ON_DARK};
    font-size: {SIZE_SM}px;
    font-weight: 600;
    padding: 10px 12px;
    border: none;
    border-right: 1px solid {PRIMARY_LIGHT};
    text-transform: uppercase;
    letter-spacing: 0.3px;
}}
QHeaderView::section:first {{
    border-top-left-radius: {RADIUS_MD};
}}
QHeaderView::section:last {{
    border-top-right-radius: {RADIUS_MD};
    border-right: none;
}}

/* ── QScrollBar ───────────────────────────────────────────────────────── */
QScrollBar:vertical {{
    background: {SURFACE_ALT};
    width: 8px;
    border-radius: 4px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {TEXT_MUTED};
    border-radius: 4px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{
    background: {TEXT_SECONDARY};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar:horizontal {{
    background: {SURFACE_ALT};
    height: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:horizontal {{
    background: {TEXT_MUTED};
    border-radius: 4px;
    min-width: 24px;
}}
QScrollBar::handle:horizontal:hover {{
    background: {TEXT_SECONDARY};
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0;
}}

/* ── QTabWidget ───────────────────────────────────────────────────────── */
QTabWidget::pane {{
    border: 1px solid {BORDER};
    border-radius: 0 {RADIUS_MD} {RADIUS_MD} {RADIUS_MD};
    background-color: #FFFFFF;
}}
QTabBar::tab {{
    background-color: {SURFACE_ALT};
    color: {TEXT_SECONDARY};
    padding: 10px 24px;
    border: 1px solid {BORDER};
    border-bottom: none;
    border-radius: {RADIUS_MD} {RADIUS_MD} 0 0;
    margin-right: 2px;
    font-weight: 500;
}}
QTabBar::tab:selected {{
    background-color: #FFFFFF;
    color: {ACCENT};
    font-weight: 600;
    border-color: {BORDER};
    border-bottom: none;
}}
QTabBar::tab:hover:!selected {{
    background-color: {BORDER};
    color: {TEXT_PRIMARY};
}}

/* ── QGroupBox ────────────────────────────────────────────────────────── */
QGroupBox {{
    border: 1px solid {BORDER};
    border-radius: {RADIUS_MD};
    margin-top: 14px;
    padding-top: 8px;
    font-weight: 600;
    color: {TEXT_SECONDARY};
    font-size: {SIZE_SM}px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    background-color: {SURFACE};
    color: {TEXT_SECONDARY};
}}

/* ── QMessageBox ──────────────────────────────────────────────────────── */
QMessageBox {{
    background-color: {SURFACE};
}}
QMessageBox QLabel {{
    color: {TEXT_PRIMARY};
    font-size: {SIZE_MD}px;
}}
QMessageBox QPushButton {{
    min-width: 90px;
    padding: 8px 20px;
}}

/* ── QMenuBar ─────────────────────────────────────────────────────────── */
QMenuBar {{
    background-color: {PRIMARY};
    color: {TEXT_ON_DARK};
    spacing: 4px;
    padding: 2px 8px;
}}
QMenuBar::item {{
    background: transparent;
    padding: 6px 14px;
    border-radius: {RADIUS_SM};
}}
QMenuBar::item:selected {{
    background-color: {PRIMARY_LIGHT};
}}
QMenu {{
    background-color: #FFFFFF;
    border: 1px solid {BORDER};
    border-radius: {RADIUS_MD};
    padding: 4px;
}}
QMenu::item {{
    padding: 8px 20px;
    border-radius: {RADIUS_SM};
    color: {TEXT_PRIMARY};
}}
QMenu::item:selected {{
    background-color: {ACCENT_LIGHT};
    color: {TEXT_PRIMARY};
}}
QMenu::separator {{
    height: 1px;
    background-color: {BORDER};
    margin: 4px 8px;
}}

/* ── QStatusBar ───────────────────────────────────────────────────────── */
QStatusBar {{
    background-color: {PRIMARY};
    color: {TEXT_MUTED};
    font-size: {SIZE_XS}px;
    padding: 2px 8px;
}}

/* ── QSplitter ────────────────────────────────────────────────────────── */
QSplitter::handle {{
    background-color: {BORDER};
    width: 1px;
}}

/* ── QFrame (Card style) ──────────────────────────────────────────────── */
QFrame[class="card"] {{
    background-color: #FFFFFF;
    border: 1px solid {BORDER};
    border-radius: {RADIUS_LG};
}}
QFrame[class="sidebar"] {{
    background-color: {PRIMARY};
    border: none;
}}

/* ── QToolTip ─────────────────────────────────────────────────────────── */
QToolTip {{
    background-color: {PRIMARY};
    color: {TEXT_ON_DARK};
    border: none;
    border-radius: {RADIUS_SM};
    padding: 6px 10px;
    font-size: {SIZE_SM}px;
}}
"""

# ── Login-specific style (dark immersive) ────────────────────────────────────
LOGIN_QSS = f"""
QWidget {{
    font-family: "{FONT_FAMILY}", "Arial", sans-serif;
    background-color: {PRIMARY};
    color: {TEXT_ON_DARK};
}}
QLineEdit {{
    background-color: rgba(255,255,255,0.08);
    border: 1.5px solid rgba(255,255,255,0.15);
    border-radius: {RADIUS_MD};
    padding: 12px 16px;
    font-size: {SIZE_MD}px;
    color: #FFFFFF;
    selection-background-color: {ACCENT};
}}
QLineEdit:focus {{
    border-color: {ACCENT};
    background-color: rgba(255,255,255,0.12);
}}
QLineEdit::placeholder {{
    color: {TEXT_MUTED};
}}
QPushButton {{
    background-color: {ACCENT};
    color: #FFFFFF;
    border: none;
    border-radius: {RADIUS_MD};
    padding: 12px 24px;
    font-size: {SIZE_LG}px;
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: {ACCENT_HOVER};
}}
QPushButton:pressed {{
    background-color: {PRIMARY_LIGHT};
}}
QPushButton[class="ghost"] {{
    background-color: transparent;
    color: {TEXT_MUTED};
    font-size: {SIZE_SM}px;
    padding: 4px;
    min-width: 0;
}}
QPushButton[class="ghost"]:hover {{
    color: #FFFFFF;
}}
QLabel {{
    background: transparent;
    color: {TEXT_ON_DARK};
}}
"""
