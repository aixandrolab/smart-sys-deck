import datetime
import psutil
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QPushButton, QPlainTextEdit, QMessageBox
)
from smartsysdeck.utils.format import human_bytes
from smartsysdeck.core.processes import resolve_process_folder


def _safe(fn, default="-"):
    try:
        v = fn()
        if v is None or v == "":
            return default
        return v
    except Exception:
        return default


class ProcessDetailDialog(QDialog):
    def __init__(self, pid: int, parent=None):
        super().__init__(parent)
        self.setObjectName("DetailDialog")
        self.setWindowTitle(f"Process Details - PID {pid}")
        self.resize(680, 600)
        self._pid = pid
        self._build_ui()
        self._load()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        self.form = QFormLayout()
        self.form.setSpacing(6)
        self.form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        self.form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        root.addLayout(self.form)

        cmd_title = QLabel("Command line")
        cmd_title.setObjectName("Dim")
        root.addWidget(cmd_title)

        self.cmd_box = QPlainTextEdit()
        self.cmd_box.setReadOnly(True)
        self.cmd_box.setMaximumHeight(80)
        root.addWidget(self.cmd_box)

        root.addStretch(1)

        btn_row = QHBoxLayout()
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self._load)
        btn_row.addWidget(self.refresh_btn)

        self.folder_btn = QPushButton("Open Folder")
        self.folder_btn.clicked.connect(self._open_folder)
        btn_row.addWidget(self.folder_btn)

        btn_row.addStretch(1)

        self.terminate_btn = QPushButton("End Process")
        self.terminate_btn.setObjectName("Danger")
        self.terminate_btn.clicked.connect(self._terminate)
        btn_row.addWidget(self.terminate_btn)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)

        root.addLayout(btn_row)

    def _clear_form(self):
        while self.form.count():
            item = self.form.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def _add_row(self, label, value):
        name_lbl = QLabel(label + ":")
        name_lbl.setObjectName("Dim")
        val_lbl = QLabel(str(value))
        val_lbl.setWordWrap(True)
        val_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.form.addRow(name_lbl, val_lbl)

    def _load(self):
        self._clear_form()

        try:
            proc = psutil.Process(self._pid)
        except psutil.NoSuchProcess:
            self._add_row("Status", "Process no longer exists")
            self.cmd_box.setPlainText("-")
            self.terminate_btn.setEnabled(False)
            self.folder_btn.setEnabled(False)
            return
        except psutil.AccessDenied:
            self._add_row("Status", "Access denied")
            self.cmd_box.setPlainText("-")
            self.terminate_btn.setEnabled(False)
            return

        rows = [
            ("PID", self._pid),
            ("Name", _safe(proc.name)),
            ("User", _safe(proc.username)),
            ("Status", _safe(proc.status)),
            ("Executable", _safe(proc.exe)),
            ("Working dir", _safe(proc.cwd)),
            ("Threads", _safe(proc.num_threads)),
            ("Nice", _safe(proc.nice)),
            ("Created", self._fmt_time(_safe(proc.create_time, None))),
        ]

        try:
            mem = proc.memory_info()
            rows.append(("Memory RSS", human_bytes(mem.rss)))
            rows.append(("Memory VMS", human_bytes(mem.vms)))
        except Exception:
            rows.append(("Memory", "n/a"))

        try:
            ct = proc.cpu_times()
            rows.append(("CPU user", f"{ct.user:.2f} s"))
            rows.append(("CPU system", f"{ct.system:.2f} s"))
        except Exception:
            rows.append(("CPU", "n/a"))

        for k, v in rows:
            self._add_row(k, v)

        try:
            cmdline = proc.cmdline()
            self.cmd_box.setPlainText(" ".join(cmdline) if cmdline else "-")
        except Exception:
            self.cmd_box.setPlainText("-")

    def _open_folder(self):
        folder = resolve_process_folder(self._pid)
        if not folder:
            QMessageBox.information(
                self, "Folder Unavailable",
                f"Cannot determine the working folder for PID {self._pid}.\n"
                "The process may have ended or you may lack permissions."
            )
            return
        ok = QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
        if not ok:
            QMessageBox.warning(
                self, "Cannot Open",
                f"Failed to open file manager for:\n{folder}"
            )

    def _terminate(self):
        reply = QMessageBox.warning(
            self, "End Process",
            f"Terminate PID {self._pid}?\n\nUnsaved data may be lost.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return
        try:
            psutil.Process(self._pid).terminate()
            self.accept()
        except psutil.NoSuchProcess:
            QMessageBox.information(self, "Gone", "Process no longer exists.")
            self.accept()
        except psutil.AccessDenied:
            QMessageBox.warning(self, "Access Denied", "Not permitted.")
        except Exception as exc:
            QMessageBox.critical(self, "Error", str(exc))

    @staticmethod
    def _fmt_time(ts):
        if not ts:
            return "-"
        try:
            return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return "-"
