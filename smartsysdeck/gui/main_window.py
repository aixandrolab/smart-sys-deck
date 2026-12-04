from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import (
    QMainWindow, QTabWidget, QWidget, QVBoxLayout, QLabel,
    QAction, QMessageBox
)

from smartsysdeck.config import APP_NAME, APP_VERSION
from smartsysdeck.gui.tabs.system_tab import SystemTab
from smartsysdeck.gui.tabs.processes_tab import ProcessesTab
from smartsysdeck.gui.tabs.services_tab import ServicesTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.resize(1200, 820)

        central = QWidget()
        central.setObjectName("CentralRoot")
        self.setCentralWidget(central)

        lay = QVBoxLayout(central)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(8)

        self.tabs = QTabWidget()
        self.system_tab = SystemTab()
        self.processes_tab = ProcessesTab()
        self.services_tab = ServicesTab()
        self.tabs.addTab(self.system_tab, "System Info")
        self.tabs.addTab(self.processes_tab, "Processes")
        self.tabs.addTab(self.services_tab, "Services")

        lay.addWidget(self.tabs, 1)

        self._build_menu()
        self._build_statusbar()

    def _build_menu(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("&File")
        exit_act = QAction("E&xit", self)
        exit_act.setShortcut(QKeySequence("Ctrl+Q"))
        exit_act.setStatusTip("Quit SmartSysDeck")
        exit_act.triggered.connect(self.close)
        file_menu.addAction(exit_act)

        view_menu = menubar.addMenu("&View")
        tabs = ["System Info", "Processes", "Services"]
        for i, name in enumerate(tabs):
            act = QAction(name, self)
            act.setShortcut(QKeySequence(f"Ctrl+{i + 1}"))
            act.setStatusTip(f"Switch to {name} tab")
            act.triggered.connect(lambda _, idx=i: self.tabs.setCurrentIndex(idx))
            view_menu.addAction(act)

        help_menu = menubar.addMenu("&Help")
        shortcuts_act = QAction("&Shortcuts", self)
        shortcuts_act.setShortcut(QKeySequence("F1"))
        shortcuts_act.setStatusTip("Show keyboard shortcuts")
        shortcuts_act.triggered.connect(self._show_shortcuts)
        help_menu.addAction(shortcuts_act)

        about_act = QAction("&About", self)
        about_act.setStatusTip(f"About {APP_NAME}")
        about_act.triggered.connect(self._show_about)
        help_menu.addAction(about_act)

    def _build_statusbar(self):
        self.status = self.statusBar()
        self.status.showMessage("Ready")

        self.permanent_cpu = QLabel("CPU: -")
        self.permanent_ram = QLabel("RAM: -")
        self.status.addPermanentWidget(self.permanent_cpu)
        self.status.addPermanentWidget(self.permanent_ram)

        self.system_tab.worker.snapshot_ready.connect(self._update_statusbar)

    def _update_statusbar(self, data):
        cpu = data["cpu"]["total"]
        ram = data["ram"]["percent"]
        self.permanent_cpu.setText(f"CPU: {cpu:.1f}%")
        self.permanent_ram.setText(f"RAM: {ram:.1f}%")

    def _show_shortcuts(self):
        text = (
            "<b>Global</b><br>"
            "<b>Ctrl+Q</b> &mdash; Quit<br>"
            "<b>Ctrl+1</b> &mdash; System Info<br>"
            "<b>Ctrl+2</b> &mdash; Processes<br>"
            "<b>Ctrl+3</b> &mdash; Services<br>"
            "<b>F1</b> &mdash; This help<br><br>"
            "<b>Processes Tab</b><br>"
            "<b>Delete</b> &mdash; End selected process<br>"
            "<b>Ctrl+D</b> &mdash; Show process details<br>"
            "<b>Ctrl+F</b> &mdash; Focus filter<br><br>"
            "<b>Services Tab</b><br>"
            "<b>Ctrl+S</b> &mdash; Start / Stop selected service<br>"
            "<b>Ctrl+E</b> &mdash; Enable / Disable autostart<br>"
            "<b>Ctrl+L</b> &mdash; Show service logs<br>"
            "<b>Ctrl+F</b> &mdash; Focus filter"
        )
        QMessageBox.information(self, "Shortcuts", text)

    def _show_about(self):
        QMessageBox.about(
            self, f"About {APP_NAME}",
            f"<b>{APP_NAME}</b> v{APP_VERSION}<br>"
            "A Linux system monitor and task manager.<br><br>"
            "Built with PyQt5 and psutil."
        )

    def closeEvent(self, event):
        self.system_tab.stop()
        self.processes_tab.stop()
        self.services_tab.stop()
        super().closeEvent(event)
