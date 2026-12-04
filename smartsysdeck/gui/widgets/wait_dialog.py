from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel


class WaitDialog(QDialog):
    def __init__(self, message="Please wait...", parent=None):
        super().__init__(parent)
        self.setObjectName("WaitDialog")
        self.setWindowTitle("Working")
        self.setWindowFlags(Qt.Dialog | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
        self.setWindowModality(Qt.WindowModal)
        self.setModal(True)
        self.setFixedSize(340, 120)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(10)

        self.label = QLabel(message)
        self.label.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.label)

        self.hint = QLabel("This may take a few seconds.")
        self.hint.setObjectName("Dim")
        self.hint.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.hint)

    def set_message(self, message):
        self.label.setText(message)

    def reject(self):
        pass

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            event.ignore()
            return
        super().keyPressEvent(event)

    def closeEvent(self, event):
        event.ignore()
