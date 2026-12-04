from smartsysdeck.config import COLORS


def build_qss() -> str:
    c = COLORS
    return f"""
    QMainWindow, QWidget#CentralRoot {{
        background-color: {c['bg']};
        color: {c['text']};
        font-family: "DejaVu Sans", "Segoe UI", sans-serif;
        font-size: 13px;
    }}

    QWidget {{
        background-color: transparent;
    }}

    QFrame#Panel {{
        background-color: {c['panel']};
        border: 1px solid {c['border']};
        border-radius: 8px;
    }}

    QLabel {{
        background-color: transparent;
    }}

    QLabel#Title {{
        color: {c['accent']};
        font-size: 16px;
        font-weight: bold;
    }}

    QLabel#Dim {{
        color: {c['text_dim']};
    }}

    QLabel#Value {{
        color: {c['text']};
        font-size: 15px;
        font-weight: bold;
    }}

    QProgressBar {{
        background-color: {c['bg']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        height: 16px;
        text-align: center;
        color: {c['text']};
        font-size: 11px;
    }}

    QProgressBar::chunk {{
        background-color: {c['accent']};
        border-radius: 3px;
    }}

    QScrollArea {{
        border: none;
        background: transparent;
    }}

    QScrollArea > QWidget > QWidget {{
        background: transparent;
    }}

    QScrollBar:vertical {{
        background: transparent;
        width: 10px;
        margin: 0;
    }}

    QScrollBar::handle:vertical {{
        background: {c['border']};
        border-radius: 5px;
        min-height: 20px;
    }}

    QScrollBar::handle:vertical:hover {{
        background: {c['accent']};
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}

    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
        background: transparent;
    }}
    """
