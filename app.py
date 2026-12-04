import sys
from PyQt5.QtWidgets import QApplication

from smartsysdeck.config import APP_NAME
from smartsysdeck.gui.main_window import MainWindow
from smartsysdeck.gui.theme import build_qss


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyleSheet(build_qss())

    win = MainWindow()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
