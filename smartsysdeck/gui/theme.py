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
        color: {c['text']};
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

    QDialog, QDialog#DetailDialog, QDialog#AboutDialog,
    QDialog#UserGuideDialog, QDialog#CronEditDialog {{
        background-color: {c['panel']};
        color: {c['text']};
    }}

    QDialog QLabel {{
        color: {c['text']};
        background: transparent;
    }}

    QDialog QLabel#Dim {{
        color: {c['text_dim']};
    }}

    QDialog#WaitDialog {{
        background-color: {c['panel']};
        border: 1px solid {c['accent']};
        border-radius: 8px;
    }}

    QDialog#WaitDialog QLabel {{
        color: {c['text']};
        background: transparent;
    }}

    QDialog#WaitDialog QLabel#Dim {{
        color: {c['text_dim']};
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

    QTabWidget::pane {{
        border: 1px solid {c['border']};
        background-color: {c['panel']};
        border-radius: 8px;
        top: -1px;
    }}

    QTabBar::tab {{
        background-color: {c['bg']};
        color: {c['text_dim']};
        padding: 8px 18px;
        border: 1px solid {c['border']};
        border-bottom: none;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        margin-right: 2px;
    }}

    QTabBar::tab:selected {{
        background-color: {c['panel']};
        color: {c['accent']};
    }}

    QTabBar::tab:hover:!selected {{
        color: {c['text']};
    }}

    QLineEdit {{
        background-color: {c['bg']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        padding: 6px 10px;
        selection-background-color: {c['accent']};
        selection-color: {c['bg']};
    }}

    QLineEdit:focus {{
        border: 1px solid {c['accent']};
    }}

    QComboBox {{
        background-color: {c['bg']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        padding: 6px 10px;
    }}

    QComboBox:focus {{
        border: 1px solid {c['accent']};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 20px;
    }}

    QComboBox QAbstractItemView {{
        background-color: {c['panel']};
        color: {c['text']};
        selection-background-color: {c['accent']};
        selection-color: {c['bg']};
        border: 1px solid {c['border']};
        outline: none;
    }}

    QRadioButton {{
        color: {c['text']};
        background: transparent;
        padding: 2px 4px;
    }}

    QRadioButton::indicator {{
        width: 14px;
        height: 14px;
        border-radius: 7px;
        border: 1px solid {c['border']};
        background-color: {c['bg']};
    }}

    QRadioButton::indicator:checked {{
        border: 1px solid {c['accent']};
        background-color: {c['accent']};
    }}
    
        QGroupBox {{
        background-color: transparent;
        border: 1px solid {c['border']};
        border-radius: 6px;
        margin-top: 12px;
        padding: 10px 8px 8px 8px;
        color: {c['accent']};
        font-weight: bold;
    }}

    QGroupBox::title {{
        subcontrol-origin: margin;
        subcontrol-position: top left;
        padding: 0 6px;
        left: 10px;
        color: {c['accent']};
    }}

    QGroupBox QLabel {{
        color: {c['text']};
        font-weight: normal;
    }}

    QCheckBox {{
        color: {c['text']};
        background: transparent;
        spacing: 8px;
        padding: 2px;
    }}

    QCheckBox::indicator {{
        width: 16px;
        height: 16px;
        border-radius: 3px;
        border: 1px solid {c['border']};
        background-color: {c['bg']};
    }}

    QCheckBox::indicator:hover {{
        border: 1px solid {c['accent']};
    }}

    QCheckBox::indicator:checked {{
        background-color: {c['accent']};
        border: 1px solid {c['accent']};
    }}

    QPushButton {{
        background-color: {c['bg']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        padding: 6px 16px;
    }}

    QPushButton:hover {{
        border: 1px solid {c['accent']};
        color: {c['accent']};
    }}

    QPushButton:pressed {{
        background-color: {c['panel']};
    }}

    QPushButton:disabled {{
        color: {c['text_dim']};
    }}

    QPushButton#Danger {{
        border: 1px solid {c['danger']};
        color: {c['danger']};
    }}

    QPushButton#Danger:hover {{
        background-color: {c['danger']};
        color: {c['bg']};
    }}

    QPushButton#Success {{
        border: 1px solid {c['ok']};
        color: {c['ok']};
    }}

    QPushButton#Success:hover {{
        background-color: {c['ok']};
        color: {c['bg']};
    }}

    QTableView, QTableWidget {{
        background-color: {c['panel']};
        alternate-background-color: {c['panel']};
        color: {c['text']};
        gridline-color: {c['border']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        selection-background-color: {c['accent']};
        selection-color: {c['bg']};
        outline: none;
    }}

    QTableWidget::item, QTableView::item {{
        padding: 4px 6px;
        background: transparent;
        border: none;
    }}

    QTableWidget::item:selected, QTableView::item:selected {{
        background-color: {c['accent']};
        color: {c['bg']};
    }}

    QHeaderView::section {{
        background-color: {c['bg']};
        color: {c['accent']};
        padding: 6px 8px;
        border: none;
        border-bottom: 1px solid {c['border']};
        border-right: 1px solid {c['border']};
        font-weight: bold;
    }}

    QTableCornerButton::section {{
        background-color: {c['bg']};
        border: none;
    }}

    QPlainTextEdit, QTextBrowser {{
        background-color: {c['bg']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        padding: 6px;
        selection-background-color: {c['accent']};
        selection-color: {c['bg']};
    }}

    QListWidget {{
        background-color: {c['bg']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 4px;
    }}

    QListWidget::item:selected {{
        background-color: {c['accent']};
        color: {c['bg']};
    }}

    QMenuBar {{
        background-color: {c['panel']};
        color: {c['text']};
    }}

    QMenuBar::item {{
        padding: 4px 10px;
        background: transparent;
    }}

    QMenuBar::item:selected {{
        background-color: {c['accent']};
        color: {c['bg']};
    }}

    QMenu {{
        background-color: {c['panel']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        padding: 4px;
    }}

    QMenu::item {{
        padding: 6px 22px 6px 14px;
        border-radius: 4px;
    }}

    QMenu::item:selected {{
        background-color: {c['accent']};
        color: {c['bg']};
    }}

    QMenu::separator {{
        height: 1px;
        background: {c['border']};
        margin: 4px 8px;
    }}

    QStatusBar {{
        background-color: {c['panel']};
        color: {c['text_dim']};
        border-top: 1px solid {c['border']};
    }}

    QStatusBar QLabel {{
        color: {c['text_dim']};
        padding: 0 8px;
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

    QScrollBar:horizontal {{
        background: transparent;
        height: 10px;
        margin: 0;
    }}

    QScrollBar::handle:horizontal {{
        background: {c['border']};
        border-radius: 5px;
        min-width: 20px;
    }}

    QScrollBar::handle:horizontal:hover {{
        background: {c['accent']};
    }}

    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0;
    }}

    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
        background: transparent;
    }}

    QMessageBox {{
        background-color: {c['panel']};
    }}

    QMessageBox QLabel {{
        color: {c['text']};
        background: transparent;
    }}

    QFrame#Separator {{
        background-color: {c['border']};
        max-height: 1px;
    }}
    """
