from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPlainTextEdit, QPushButton
)
from smartsysdeck.core.services import get_service_logs


class ServiceLogDialog(QDialog):
    def __init__(self, service_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Logs - {service_name}")
        self.resize(820, 560)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        title = QLabel(f"journalctl -u {service_name}")
        title.setObjectName("Dim")
        lay.addWidget(title)

        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        self.text.setPlainText(get_service_logs(service_name))
        lay.addWidget(self.text, 1)

        btn_row = QHBoxLayout()
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self._refresh)
        btn_row.addWidget(refresh_btn)
        btn_row.addStretch(1)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        lay.addLayout(btn_row)

        self._service_name = service_name

    def _refresh(self):
        self.text.setPlainText(get_service_logs(self._service_name))
