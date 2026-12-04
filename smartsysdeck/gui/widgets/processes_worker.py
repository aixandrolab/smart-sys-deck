from PyQt5.QtCore import QThread, pyqtSignal
from smartsysdeck.core.processes import ProcessMonitor


class ProcessesWorker(QThread):
    snapshot_ready = pyqtSignal(list)

    def __init__(self, interval_ms: int, parent=None):
        super().__init__(parent)
        self._interval_ms = interval_ms
        self._running = True
        self._monitor = ProcessMonitor()

    def run(self):
        self._monitor.snapshot()
        self.msleep(300)
        while self._running:
            try:
                data = self._monitor.snapshot()
                self.snapshot_ready.emit(data)
            except Exception as exc:
                print(f"[ProcessesWorker] error: {exc}")
            self.msleep(self._interval_ms)

    def stop(self):
        self._running = False
        self.wait(2000)
