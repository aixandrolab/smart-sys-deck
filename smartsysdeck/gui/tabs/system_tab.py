from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QFrame, QGridLayout, QProgressBar
)

from smartsysdeck.config import REFRESH_INTERVAL_MS
from smartsysdeck.utils.format import human_bytes, human_rate
from smartsysdeck.gui.widgets.monitor_worker import MonitorWorker
from smartsysdeck.gui.widgets.core_bar import CoreBar
from smartsysdeck.gui.widgets.stat_card import StatCard
from smartsysdeck.core.system_info import get_full_system_info


class SystemTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._sysinfo = get_full_system_info()
        self._gpu_widgets = []
        self.core_bars = []
        self._core_rows = 0
        self._core_columns = 0
        self._build_ui()
        self.worker = MonitorWorker(REFRESH_INTERVAL_MS, self)
        self.worker.snapshot_ready.connect(self._on_snapshot)
        self.worker.start()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        lay = QVBoxLayout(content)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(12)

        info_grid = QGridLayout()
        info_grid.setSpacing(12)

        sys_card = QFrame()
        sys_card.setObjectName("Panel")
        sys_lay = QVBoxLayout(sys_card)
        sys_lay.setContentsMargins(12, 10, 12, 10)
        sys_lay.setSpacing(4)

        title = QLabel("System")
        title.setObjectName("Title")
        sys_lay.addWidget(title)

        self._add_info_row(sys_lay, "Distro", self._sysinfo["distro"])
        self._add_info_row(sys_lay, "Kernel", self._sysinfo["kernel"])
        self._add_info_row(sys_lay, "Host", self._sysinfo["hostname"])
        self._add_info_row(sys_lay, "Uptime", self._sysinfo["uptime"])

        gpus = self._sysinfo["gpus"]
        if gpus:
            gpu_card = QFrame()
            gpu_card.setObjectName("Panel")
            gpu_lay = QVBoxLayout(gpu_card)
            gpu_lay.setContentsMargins(12, 10, 12, 10)
            gpu_lay.setSpacing(6)

            gpu_title = QLabel("GPU")
            gpu_title.setObjectName("Title")
            gpu_lay.addWidget(gpu_title)

            for i, gpu in enumerate(gpus):
                name_lbl = QLabel(gpu["name"])
                name_lbl.setWordWrap(True)
                gpu_lay.addWidget(name_lbl)

                detail_lbl = None
                bar = None
                if gpu.get("util") is not None:
                    detail_lbl = QLabel("")
                    detail_lbl.setObjectName("Dim")
                    gpu_lay.addWidget(detail_lbl)

                    bar = QProgressBar()
                    bar.setRange(0, 100)
                    bar.setValue(0)
                    bar.setTextVisible(False)
                    bar.setFixedHeight(8)
                    gpu_lay.addWidget(bar)

                    self._update_gpu_widgets_for(
                        i, gpu, detail_lbl, bar
                    )

                self._gpu_widgets.append({
                    "name_lbl": name_lbl,
                    "detail_lbl": detail_lbl,
                    "bar": bar,
                })

                if i < len(gpus) - 1:
                    sep = QFrame()
                    sep.setFrameShape(QFrame.HLine)
                    sep.setObjectName("Separator")
                    gpu_lay.addWidget(sep)

            info_grid.addWidget(sys_card, 0, 0)
            info_grid.addWidget(gpu_card, 0, 1)
        else:
            info_grid.addWidget(sys_card, 0, 0, 1, 2)

        lay.addLayout(info_grid)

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

        scroll_cores = QScrollArea()
        scroll_cores.setWidgetResizable(True)
        scroll_cores.setWidget(self.cores_container)
        scroll_cores.setMinimumHeight(220)
        cpu_lay.addWidget(scroll_cores)
        lay.addWidget(cpu_panel)

        cards = QGridLayout()
        cards.setSpacing(12)

        self.ram_card = StatCard("RAM")
        self.swap_card = StatCard("Swap")
        self.disk_card = StatCard("Disk /")
        self.net_card = StatCard("Network", with_bar=False)

        cards.addWidget(self.ram_card, 0, 0)
        cards.addWidget(self.swap_card, 0, 1)
        cards.addWidget(self.disk_card, 1, 0)
        cards.addWidget(self.net_card, 1, 1)
        lay.addLayout(cards)

        self.status_lbl = QLabel("Loading...")
        self.status_lbl.setObjectName("Dim")
        lay.addWidget(self.status_lbl)
        lay.addStretch(1)

        scroll.setWidget(content)
        outer.addWidget(scroll)

    @staticmethod
    def _update_gpu_widgets_for(i, gpu, detail_lbl, bar):
        vram_used = human_bytes(gpu["mem_used"] * 1024 * 1024)
        vram_total = human_bytes(gpu["mem_total"] * 1024 * 1024)
        detail_lbl.setText(
            f"VRAM: {vram_used} / {vram_total}   "
            f"Utilization: {gpu['util']:.0f}%"
        )
        bar.setValue(int(gpu["util"]))

    @staticmethod
    def _add_info_row(layout, label, value):
        row = QWidget()
        row_lay = QHBoxLayout(row)
        row_lay.setContentsMargins(0, 0, 0, 0)
        row_lay.setSpacing(6)

        key_lbl = QLabel(f"{label}:")
        key_lbl.setObjectName("Dim")
        key_lbl.setFixedWidth(70)
        key_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        val_lbl = QLabel(str(value))
        val_lbl.setWordWrap(True)
        val_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)

        row_lay.addWidget(key_lbl)
        row_lay.addWidget(val_lbl, 1)

        layout.addWidget(row)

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

    def _update_gpus(self, gpus):
        if not gpus:
            return
        for i, gpu in enumerate(gpus):
            if i >= len(self._gpu_widgets):
                break
            w = self._gpu_widgets[i]
            if gpu.get("util") is not None and w["detail_lbl"] is not None:
                self._update_gpu_widgets_for(i, gpu, w["detail_lbl"], w["bar"])

    def _on_snapshot(self, data: dict):
        self._update_gpus(data.get("gpus"))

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

    def stop(self):
        self.worker.stop()
