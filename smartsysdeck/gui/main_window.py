from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import (
    QMainWindow, QTabWidget, QWidget, QVBoxLayout, QLabel,
    QAction, QMessageBox
)

from smartsysdeck.config import APP_NAME, APP_VERSION
from smartsysdeck.gui.tabs.system_tab import SystemTab
from smartsysdeck.gui.tabs.processes_tab import ProcessesTab
from smartsysdeck.gui.tabs.services_tab import ServicesTab
from smartsysdeck.gui.widgets.user_guide_dialog import UserGuideDialog
from smartsysdeck.gui.widgets.about_dialog import AboutDialog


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

        guide_act = QAction("&User Guide", self)
        guide_act.setShortcut(QKeySequence("F1"))
        guide_act.setStatusTip("Open the SmartSysDeck user guide")
        guide_act.triggered.connect(self._show_user_guide)
        help_menu.addAction(guide_act)

        shortcuts_act = QAction("&Keyboard Shortcuts", self)
        shortcuts_act.setShortcut(QKeySequence("Shift+F1"))
        shortcuts_act.setStatusTip("Show keyboard shortcuts")
        shortcuts_act.triggered.connect(self._show_shortcuts)
        help_menu.addAction(shortcuts_act)

        help_menu.addSeparator()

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

    def _show_user_guide(self):
        dlg = UserGuideDialog(self)
        dlg.exec_()

    def _show_shortcuts(self):
        text = (
            "<b>Global</b><br>"
            "<b>Ctrl+Q</b> &mdash; Quit<br>"
            "<b>Ctrl+1</b> &mdash; System Info<br>"
            "<b>Ctrl+2</b> &mdash; Processes<br>"
            "<b>Ctrl+3</b> &mdash; Services<br>"
            "<b>F1</b> &mdash; User Guide<br>"
            "<b>Shift+F1</b> &mdash; This help<br><br>"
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
        QMessageBox.information(self, "Keyboard Shortcuts", text)

    def _show_about(self):
        dlg = AboutDialog(self)
        dlg.exec_()

    def _has_running_action(self):
        worker = getattr(self.services_tab, "_action_worker", None)
        return worker is not None and worker.isRunning()

    def closeEvent(self, event):
        if self._has_running_action():
            QMessageBox.warning(
                self, "Action in Progress",
                "A systemd action is still running. "
                "Wait for it to finish before quitting."
            )
            event.ignore()
            return

        reply = QMessageBox.question(
            self, "Quit SmartSysDeck",
            f"Are you sure you want to quit {APP_NAME}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            event.ignore()
            return

        self.system_tab.stop()
        self.processes_tab.stop()
        self.services_tab.stop()
        event.accept()
        super().closeEvent(event)
