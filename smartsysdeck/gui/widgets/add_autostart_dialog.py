from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QPushButton, QMessageBox
)
from smartsysdeck.core.services import list_all_service_files, list_enabled_services


class AddAutostartDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Service to Autostart")
        self.resize(620, 520)
        self._selected = None
        self._build_ui()
        self._load()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        self.filter_edit = QLineEdit()
        self.filter_edit.setPlaceholderText("Filter services...")
        self.filter_edit.textChanged.connect(self._apply_filter)
        lay.addWidget(self.filter_edit)

        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(self._accept_item)
        lay.addWidget(self.list, 1)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        self.ok_btn = QPushButton("Enable")
        self.ok_btn.setEnabled(False)
        self.ok_btn.clicked.connect(self._accept_selected)
        btn_row.addWidget(self.ok_btn)

        lay.addLayout(btn_row)

        self.list.itemSelectionChanged.connect(
            lambda: self.ok_btn.setEnabled(self.list.currentItem() is not None)
        )

    def _load(self):
        enabled = list_enabled_services()
        self._all_items = [
            u for u in list_all_service_files() if u["name"] not in enabled
        ]
        self._render()

    def _apply_filter(self, _text):
        self._render()

    def _render(self):
        text = self.filter_edit.text().strip().lower()
        self.list.clear()
        for u in self._all_items:
            if text and text not in u["name"].lower():
                continue
            item = QListWidgetItem(f"{u['name']}   [{u['state']}]")
            item.setData(Qt.UserRole, u["name"])
            self.list.addItem(item)

    def _accept_item(self, item):
        self._selected = item.data(Qt.UserRole)
        self.accept()

    def _accept_selected(self):
        item = self.list.currentItem()
        if item is None:
            QMessageBox.information(self, "No Selection", "Select a service.")
            return
        self._selected = item.data(Qt.UserRole)
        self.accept()

    def selected_service(self):
        return self._selected
