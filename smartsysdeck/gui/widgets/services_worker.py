import threading
from PyQt5.QtCore import QThread, pyqtSignal
from smartsysdeck.core.services import list_services, list_enabled_services


class ServicesWorker(QThread):
    snapshot_ready = pyqtSignal(list)

    def __init__(self, interval_ms=5000, parent=None):
        super().__init__(parent)
        self._interval_ms = interval_ms
        self._running = True
        self._wake = threading.Event()

    def run(self):
        while self._running:
            try:
                services = list_services()
                enabled = list_enabled_services()
                for s in services:
                    s["enabled"] = s["name"] in enabled
                self.snapshot_ready.emit(services)
            except Exception as exc:
                print(f"[ServicesWorker] {exc}")
            self._wake.wait(self._interval_ms / 1000.0)
            self._wake.clear()

    def request_refresh(self):
        self._wake.set()

    def stop(self):
        self._running = False
        self._wake.set()
        self.wait(2000)
