import os
import psutil
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QDesktopServices, QKeySequence
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QPushButton, QMessageBox, QHeaderView,
    QLineEdit, QMenu, QApplication, QShortcut
)

from smartsysdeck.utils.format import human_bytes
from smartsysdeck.gui.widgets.processes_worker import ProcessesWorker
from smartsysdeck.gui.widgets.process_detail_dialog import ProcessDetailDialog
from smartsysdeck.core.processes import resolve_process_folder


PROCESS_REFRESH_MS = 2000


class NumericItem(QTableWidgetItem):
    def __lt__(self, other):
        a = self.data(Qt.UserRole)
        b = other.data(Qt.UserRole)
        if a is None or b is None:
            return super().__lt__(other)
        return a < b


class ProcessesTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._processes = []
        self._build_ui()
        self._setup_shortcuts()
        self._worker = ProcessesWorker(PROCESS_REFRESH_MS, self)
        self._worker.snapshot_ready.connect(self._on_snapshot)
        self._worker.start()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(8)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        self.filter_edit = QLineEdit()
        self.filter_edit.setPlaceholderText("Filter by name or PID...")
        self.filter_edit.textChanged.connect(self._apply_filter)
        toolbar.addWidget(self.filter_edit, 1)

        self.kill_btn = QPushButton("End Process")
        self.kill_btn.setObjectName("Danger")
        self.kill_btn.clicked.connect(self._kill_selected)
        toolbar.addWidget(self.kill_btn)

        lay.addLayout(toolbar)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["PID", "Name", "User", "CPU %", "Memory"]
        )
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSortingEnabled(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._show_details)
        self.table.setColumnWidth(0, 80)
        self.table.setColumnWidth(2, 140)
        self.table.setColumnWidth(3, 90)
        self.table.setColumnWidth(4, 120)

        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._show_context_menu)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.Stretch)

        lay.addWidget(self.table, 1)

        self.footer_lbl = QLabel("")
        self.footer_lbl.setObjectName("Dim")
        lay.addWidget(self.footer_lbl)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Delete"), self, self._kill_selected)
        QShortcut(QKeySequence("Ctrl+D"), self, self._show_details_selected)
        QShortcut(QKeySequence("Ctrl+F"), self, self._focus_filter)

    def _focus_filter(self):
        self.filter_edit.setFocus()
        self.filter_edit.selectAll()

    def _show_details_selected(self):
        row = self.table.currentRow()
        if row < 0:
            return
        item = self.table.item(row, 0)
        if item is None:
            return
        pid = item.data(Qt.UserRole)
        dlg = ProcessDetailDialog(pid, self)
        dlg.exec_()

    def _on_snapshot(self, processes: list):
        self._processes = processes
        self._render()

    def _apply_filter(self, _text: str):
        self._render()

    def _render(self):
        filter_text = self.filter_edit.text().strip().lower()
        rows = []
        for p in self._processes:
            if filter_text:
                if (filter_text not in p["name"].lower()
                        and filter_text not in str(p["pid"])):
                    continue
            rows.append(p)

        rows.sort(key=lambda x: x["cpu"], reverse=True)

        scroll_pos = self.table.verticalScrollBar().value()
        selected_pid = self._selected_pid()

        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))

        for i, p in enumerate(rows):
            pid_item = QTableWidgetItem(str(p["pid"]))
            pid_item.setData(Qt.UserRole, p["pid"])
            pid_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            name_item = QTableWidgetItem(p["name"])
            name_item.setData(Qt.UserRole, p["name"])
            user_item = QTableWidgetItem(p["user"])

            cpu_item = NumericItem(f"{p['cpu']:.1f}")
            cpu_item.setData(Qt.UserRole, p["cpu"])
            cpu_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            mem_item = NumericItem(human_bytes(p["mem_rss"]))
            mem_item.setData(Qt.UserRole, p["mem_rss"])
            mem_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            self.table.setItem(i, 0, pid_item)
            self.table.setItem(i, 1, name_item)
            self.table.setItem(i, 2, user_item)
            self.table.setItem(i, 3, cpu_item)
            self.table.setItem(i, 4, mem_item)

        self.table.setSortingEnabled(True)
        self.table.verticalScrollBar().setValue(scroll_pos)

        if selected_pid is not None:
            for i in range(self.table.rowCount()):
                if self.table.item(i, 0).data(Qt.UserRole) == selected_pid:
                    self.table.selectRow(i)
                    break

        self.footer_lbl.setText(
            f"{len(rows)} of {len(self._processes)} processes shown"
        )

    def _selected_pid(self):
        sel = self.table.selectedItems()
        if not sel:
            return None
        return self.table.item(sel[0].row(), 0).data(Qt.UserRole)

    def _show_context_menu(self, pos):
        index = self.table.indexAt(pos)
        if not index.isValid():
            return
        self.table.selectRow(index.row())

        menu = QMenu(self)
        details_action = menu.addAction("Process Details")
        folder_action = menu.addAction("Open Working Folder")
        end_action = menu.addAction("End Process")
        menu.addSeparator()
        copy_pid_action = menu.addAction("Copy PID")
        copy_name_action = menu.addAction("Copy Name")

        chosen = menu.exec_(self.table.viewport().mapToGlobal(pos))
        if chosen == details_action:
            self._show_details(index)
        elif chosen == folder_action:
            self._open_folder()
        elif chosen == end_action:
            self._kill_selected()
        elif chosen == copy_pid_action:
            pid = self._selected_pid()
            if pid is not None:
                QApplication.clipboard().setText(str(pid))
        elif chosen == copy_name_action:
            name_item = self.table.item(index.row(), 1)
            if name_item is not None:
                QApplication.clipboard().setText(name_item.text())

    def _open_folder(self):
        pid = self._selected_pid()
        if pid is None:
            return
        folder = resolve_process_folder(pid)
        if not folder:
            QMessageBox.information(
                self, "Folder Unavailable",
                f"Cannot determine the working folder for PID {pid}.\n"
                "The process may have ended or you may lack permissions."
            )
            return
        ok = QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
        if not ok:
            QMessageBox.warning(
                self, "Cannot Open",
                f"Failed to open file manager for:\n{folder}"
            )

    def _show_details(self, index):
        item = self.table.item(index.row(), 0)
        if item is None:
            return
        pid = item.data(Qt.UserRole)
        dlg = ProcessDetailDialog(pid, self)
        dlg.exec_()

    def _kill_selected(self):
        pid = self._selected_pid()
        if pid is None:
            QMessageBox.information(
                self, "No Selection", "Select a process first."
            )
            return
        if pid == os.getpid():
            QMessageBox.warning(
                self, "Refused",
                "You cannot end SmartSysDeck itself."
            )
            return
        if pid == 1:
            QMessageBox.warning(
                self, "Refused",
                "PID 1 (init/systemd) cannot be terminated."
            )
            return

        try:
            name = psutil.Process(pid).name()
        except psutil.NoSuchProcess:
            QMessageBox.warning(
                self, "Gone",
                f"Process {pid} no longer exists."
            )
            return
        except psutil.AccessDenied:
            name = "unknown"

        reply = QMessageBox.warning(
            self, "End Process",
            f"Terminate process '{name}' (PID {pid})?\n\n"
            "Unsaved data in that process may be lost.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            psutil.Process(pid).terminate()
        except psutil.AccessDenied:
            QMessageBox.warning(
                self, "Access Denied",
                f"Not permitted to terminate PID {pid}.\n"
                "It likely belongs to another user."
            )
        except psutil.NoSuchProcess:
            pass
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Failed to terminate: {exc}")

    def stop(self):
        self._worker.stop()
