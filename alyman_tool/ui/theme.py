"""Modern QSS theme for ALYMAN Service Tool (dark, blue accent)."""

ACCENT = "#2f7bf6"
ACCENT_DARK = "#1f5fd0"
BG = "#0f1523"
PANEL = "#161d2e"
PANEL_2 = "#1c2740"
BORDER = "#26324d"
TEXT = "#e7ecf5"
MUTED = "#8a97ad"
DANGER = "#e5484d"
OK = "#2fb37a"

STYLE = f"""
* {{
    font-family: 'Segoe UI', 'Cairo', 'Tahoma', sans-serif;
    font-size: 13px;
    color: {TEXT};
}}
QMainWindow, QWidget {{ background: {BG}; }}

#Header {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #12203f, stop:1 #0f1523);
    border-bottom: 1px solid {BORDER};
}}
#Brand {{ font-size: 20px; font-weight: 800; color: {TEXT}; }}
#BrandSub {{ font-size: 11px; color: {MUTED}; }}

QTabWidget::pane {{ border: 1px solid {BORDER}; border-radius: 8px; background: {PANEL}; }}
QTabBar::tab {{
    background: {PANEL_2};
    color: {MUTED};
    padding: 8px 16px;
    margin-right: 3px;
    border-top-left-radius: 7px;
    border-top-right-radius: 7px;
    font-weight: 600;
}}
QTabBar::tab:selected {{ background: {ACCENT}; color: white; }}
QTabBar::tab:hover {{ color: {TEXT}; }}

QGroupBox {{
    border: 1px solid {BORDER};
    border-radius: 10px;
    margin-top: 14px;
    padding: 12px;
    background: {PANEL};
    font-weight: 700;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 2px 8px;
    color: {ACCENT};
}}

QPushButton {{
    background: {PANEL_2};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 9px 12px;
    color: {TEXT};
    font-weight: 600;
}}
QPushButton:hover {{ border: 1px solid {ACCENT}; background: #223255; }}
QPushButton:pressed {{ background: {ACCENT_DARK}; }}
QPushButton:disabled {{ color: {MUTED}; background: #141b2b; }}

QPushButton#Primary {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 {ACCENT}, stop:1 {ACCENT_DARK});
    border: none; color: white;
}}
QPushButton#Primary:hover {{ background: {ACCENT}; }}
QPushButton#Danger {{ background: {DANGER}; border: none; color: white; }}
QPushButton#Ghost {{ background: transparent; }}

QLineEdit, QComboBox {{
    background: {PANEL_2};
    border: 1px solid {BORDER};
    border-radius: 7px;
    padding: 7px 10px;
    selection-background-color: {ACCENT};
}}
QComboBox::drop-down {{ border: none; }}
QComboBox QAbstractItemView {{
    background: {PANEL_2};
    border: 1px solid {BORDER};
    selection-background-color: {ACCENT};
}}

QPlainTextEdit, QTextEdit {{
    background: #0a0f1a;
    border: 1px solid {BORDER};
    border-radius: 8px;
    color: #cfe3ff;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 12px;
}}

QLabel#Warn {{
    background: #2a1720;
    border: 1px solid #5a2732;
    border-radius: 8px;
    color: #ffb3bd;
    padding: 8px;
    font-size: 11px;
}}
QLabel#StatusOk {{ color: {OK}; font-weight: 700; }}
QLabel#StatusBad {{ color: {DANGER}; font-weight: 700; }}
QLabel#SectionTitle {{ color: {ACCENT}; font-weight: 800; }}

QScrollBar:vertical {{ background: {BG}; width: 10px; margin: 0; }}
QScrollBar::handle:vertical {{ background: {BORDER}; border-radius: 5px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {ACCENT}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}

#StatusBar {{ background: {PANEL}; border-top: 1px solid {BORDER}; color: {MUTED}; }}
"""
