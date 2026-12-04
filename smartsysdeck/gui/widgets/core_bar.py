from PyQt5.QtWidgets import QWidget, QHBoxLayout, QLabel, QProgressBar


class CoreBar(QWidget):
    def __init__(self, core_index: int, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        self.label = QLabel(f"CPU{core_index}")
        self.label.setObjectName("Dim")
        self.label.setFixedWidth(52)

        self.bar = QProgressBar()
        self.bar.setRange(0, 1000)
        self.bar.setTextVisible(True)

        lay.addWidget(self.label)
        lay.addWidget(self.bar, 1)

    def set_value(self, percent: float):
        self.bar.setValue(int(round(percent * 10)))
        self.bar.setFormat(f"{percent:.1f}%")
