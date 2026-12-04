from PyQt5.QtWidgets import (
    QMainWindow, QTabWidget, QWidget, QVBoxLayout, QLabel
)

from smartsysdeck.config import APP_NAME, APP_VERSION
from smartsysdeck.gui.tabs.system_tab import SystemTab
from smartsysdeck.gui.tabs.processes_tab import ProcessesTab
from smartsysdeck.gui.tabs.services_tab import ServicesTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.resize(1150, 780)

        central = QWidget()
        central.setObjectName("CentralRoot")
        self.setCentralWidget(central)

        lay = QVBoxLayout(central)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(8)

        title = QLabel(APP_NAME)
        title.setObjectName("Title")
        lay.addWidget(title)

        self.tabs = QTabWidget()
        self.system_tab = SystemTab()
        self.processes_tab = ProcessesTab()
        self.services_tab = ServicesTab()
        self.tabs.addTab(self.system_tab, "System Info")
        self.tabs.addTab(self.processes_tab, "Processes")
        self.tabs.addTab(self.services_tab, "Services")

        lay.addWidget(self.tabs, 1)

    def closeEvent(self, event):
        self.system_tab.stop()
        self.processes_tab.stop()
        self.services_tab.stop()
        super().closeEvent(event)
