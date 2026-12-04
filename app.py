import sys
from pathlib import Path

from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication

from smartsysdeck.config import APP_NAME
from smartsysdeck.gui.main_window import MainWindow
from smartsysdeck.gui.theme import build_qss


def _icon_path():
    root = Path(__file__).resolve().parent
    for rel in ("data/images/avatar.png", "resources/icons/avatar.png"):
        p = root / rel
        if p.exists():
            return str(p)
    return ""


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)

    icon = _icon_path()
    if icon:
        app.setWindowIcon(QIcon(icon))

    app.setStyleSheet(build_qss())

    win = MainWindow()
    if icon:
        win.setWindowIcon(QIcon(icon))
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
