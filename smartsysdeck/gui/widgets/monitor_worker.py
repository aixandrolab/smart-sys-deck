from PyQt5.QtCore import QThread, pyqtSignal
from smartsysdeck.core.monitor import SystemMonitor


class MonitorWorker(QThread):

    snapshot_ready = pyqtSignal(dict)

    def __init__(self, interval_ms: int, parent=None):
        super().__init__(parent)
        self._interval_ms = interval_ms
        self._running = True
        self._monitor = SystemMonitor()

    def run(self):
        while self._running:
            try:
                data = self._monitor.snapshot()
                self.snapshot_ready.emit(data)
            except Exception as exc:
                print(f"[MonitorWorker] error: {exc}")
            self.msleep(self._interval_ms)

    def stop(self):
        self._running = False
        self.wait(2000)
