from PyQt5.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar
)


class StatCard(QFrame):

    def __init__(self, title: str, with_bar: bool = True, parent=None):
        super().__init__(parent)
        self.setObjectName("Panel")

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 10)
        root.setSpacing(6)

        header = QHBoxLayout()
        self.title_lbl = QLabel(title)
        self.title_lbl.setObjectName("Title")
        self.value_lbl = QLabel("—")
        self.value_lbl.setObjectName("Value")
        header.addWidget(self.title_lbl)
        header.addStretch(1)
        header.addWidget(self.value_lbl)
        root.addLayout(header)

        self.detail_lbl = QLabel("")
        self.detail_lbl.setObjectName("Dim")
        root.addWidget(self.detail_lbl)

        self.bar = None
        if with_bar:
            self.bar = QProgressBar()
            self.bar.setRange(0, 100)
            self.bar.setTextVisible(False)
            self.bar.setFixedHeight(8)
            root.addWidget(self.bar)

    def set_value(self, value_text: str, detail_text: str = "", percent=None):
        self.value_lbl.setText(value_text)
        self.detail_lbl.setText(detail_text)
        if self.bar is not None and percent is not None:
            self.bar.setValue(int(round(percent)))
