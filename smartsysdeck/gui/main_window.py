from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QLabel,
    QScrollArea, QFrame, QGridLayout
)

from smartsysdeck.config import APP_NAME, APP_VERSION, REFRESH_INTERVAL_MS
from smartsysdeck.utils.format import human_bytes, human_rate
from smartsysdeck.gui.widgets.monitor_worker import MonitorWorker
from smartsysdeck.gui.widgets.core_bar import CoreBar
from smartsysdeck.gui.widgets.stat_card import StatCard


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.resize(1000, 740)

        central = QWidget()
        central.setObjectName("CentralRoot")
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        title = QLabel(APP_NAME)
        title.setObjectName("Title")
        root.addWidget(title)

        cpu_panel = QFrame()
        cpu_panel.setObjectName("Panel")
        cpu_lay = QVBoxLayout(cpu_panel)
        cpu_lay.setContentsMargins(12, 10, 12, 10)
        cpu_lay.setSpacing(6)

        self.cpu_header = QLabel("CPU")
        self.cpu_header.setObjectName("Title")
        cpu_lay.addWidget(self.cpu_header)

        self.cores_container = QWidget()
        self.cores_grid = QGridLayout(self.cores_container)
        self.cores_grid.setContentsMargins(0, 0, 0, 0)
        self.cores_grid.setHorizontalSpacing(16)
        self.cores_grid.setVerticalSpacing(4)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.cores_container)
        scroll.setMinimumHeight(200)
        cpu_lay.addWidget(scroll)
        root.addWidget(cpu_panel)

        self.core_bars = []
        self._core_rows = 0
        self._core_columns = 0

        cards_grid = QGridLayout()
        cards_grid.setSpacing(12)

        self.ram_card = StatCard("RAM")
        self.swap_card = StatCard("Swap")
        self.disk_card = StatCard("Disk /")
        self.net_card = StatCard("Network", with_bar=False)

        cards_grid.addWidget(self.ram_card, 0, 0)
        cards_grid.addWidget(self.swap_card, 0, 1)
        cards_grid.addWidget(self.disk_card, 1, 0)
        cards_grid.addWidget(self.net_card, 1, 1)
        root.addLayout(cards_grid)

        self.status_lbl = QLabel("Loading...")
        self.status_lbl.setObjectName("Dim")
        root.addWidget(self.status_lbl)

        root.addStretch(1)

        self.worker = MonitorWorker(REFRESH_INTERVAL_MS, self)
        self.worker.snapshot_ready.connect(self._on_snapshot)
        self.worker.start()

    def _layout_for(self, count: int):
        if count <= 1:
            return 1, 1
        rows = (count + 1) // 2
        return rows, 2

    def _rebuild_core_bars(self, count: int):
        for bar in self.core_bars:
            bar.deleteLater()
        self.core_bars.clear()

        while self.cores_grid.count():
            item = self.cores_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self._core_rows, self._core_columns = self._layout_for(count)

        for i in range(count):
            cb = CoreBar(i)
            self.core_bars.append(cb)
            row = i % self._core_rows
            col = i // self._core_rows
            self.cores_grid.addWidget(cb, row, col)

        for col in range(self._core_columns):
            self.cores_grid.setColumnStretch(col, 1)

    def _on_snapshot(self, data: dict):
        cpu = data["cpu"]
        if len(self.core_bars) != cpu["cores"]:
            self._rebuild_core_bars(cpu["cores"])

        for bar, val in zip(self.core_bars, cpu["per_core"]):
            bar.set_value(val)

        freq = cpu.get("freq_mhz")
        freq_txt = f" @ {freq:.0f} MHz" if freq else ""
        self.cpu_header.setText(
            f"CPU - {cpu['total']:.1f}%{freq_txt}  ({cpu['cores']} cores)"
        )

        ram = data["ram"]
        self.ram_card.set_value(
            f"{ram['percent']:.1f}%",
            f"{human_bytes(ram['used'])} / {human_bytes(ram['total'])}",
            ram["percent"],
        )

        swap = data["swap"]
        if swap["total"] > 0:
            self.swap_card.set_value(
                f"{swap['percent']:.1f}%",
                f"{human_bytes(swap['used'])} / {human_bytes(swap['total'])}",
                swap["percent"],
            )
        else:
            self.swap_card.set_value("-", "no swap", 0)

        disk = data["disk"]
        self.disk_card.set_value(
            f"{disk['percent']:.1f}%",
            f"{human_bytes(disk['used'])} / {human_bytes(disk['total'])}",
            disk["percent"],
        )

        net = data["net"]
        self.net_card.set_value(
            f"\u2193 {human_rate(net['recv_rate'])}",
            f"\u2191 {human_rate(net['sent_rate'])}   "
            f"total \u2193{human_bytes(net['total_recv'])} \u2191{human_bytes(net['total_sent'])}",
        )

        la = data["loadavg"]
        up = int(data["uptime"])
        h, m = divmod(up // 60, 60)
        self.status_lbl.setText(
            f"Load avg: {la[0]:.2f} {la[1]:.2f} {la[2]:.2f}   |   "
            f"Uptime: {h}h {m}m"
        )

    def closeEvent(self, event):
        self.worker.stop()
        super().closeEvent(event)
