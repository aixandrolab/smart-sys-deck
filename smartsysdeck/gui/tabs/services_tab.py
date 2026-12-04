from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QPushButton, QMessageBox, QHeaderView,
    QLineEdit, QMenu, QDialog, QShortcut
)

from smartsysdeck.core.services import service_action
from smartsysdeck.gui.widgets.services_worker import ServicesWorker
from smartsysdeck.gui.widgets.service_log_dialog import ServiceLogDialog
from smartsysdeck.gui.widgets.add_autostart_dialog import AddAutostartDialog
from smartsysdeck.gui.widgets.wait_dialog import WaitDialog


SERVICES_REFRESH_MS = 5000
DESTRUCTIVE_ACTIONS = {"stop", "disable", "restart"}


class ActionWorker(QThread):
    finished = pyqtSignal(bool, str)

    def __init__(self, action, service_name, parent=None):
        super().__init__(parent)
        self._action = action
        self._service = service_name

    def run(self):
        ok, msg = service_action(self._action, self._service)
        self.finished.emit(ok, msg)


class ServicesTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._services = []
        self._action_worker = None
        self._wait_dialog = None
        self._build_ui()
        self._setup_shortcuts()
        self._worker = ServicesWorker(SERVICES_REFRESH_MS, self)
        self._worker.snapshot_ready.connect(self._on_snapshot)
        self._worker.start()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(8)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        self.filter_edit = QLineEdit()
        self.filter_edit.setPlaceholderText("Filter services...")
        self.filter_edit.textChanged.connect(self._render)
        toolbar.addWidget(self.filter_edit, 1)

        self.add_btn = QPushButton("Add to Autostart")
        self.add_btn.clicked.connect(self._add_to_autostart)
        toolbar.addWidget(self.add_btn)

        lay.addLayout(toolbar)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Service", "Load", "Active", "Sub", "Enabled", "Description"]
        )
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSortingEnabled(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._show_logs_selected)
        self.table.setColumnWidth(0, 240)
        self.table.setColumnWidth(1, 80)
        self.table.setColumnWidth(2, 90)
        self.table.setColumnWidth(3, 100)
        self.table.setColumnWidth(4, 90)

        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._show_context_menu)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(5, QHeaderView.Stretch)

        lay.addWidget(self.table, 1)

        self.footer_lbl = QLabel("")
        self.footer_lbl.setObjectName("Dim")
        lay.addWidget(self.footer_lbl)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+S"), self, self._toggle_start_stop)
        QShortcut(QKeySequence("Ctrl+E"), self, self._toggle_autostart)
        QShortcut(QKeySequence("Ctrl+L"), self, self._show_logs_current)
        QShortcut(QKeySequence("Ctrl+F"), self, self._focus_filter)

    def _focus_filter(self):
        self.filter_edit.setFocus()
        self.filter_edit.selectAll()

    def _toggle_start_stop(self):
        service = self._selected_service()
        if not service:
            return
        info = self._get_service_info(service)
        if info is None:
            return
        if info["active"] == "active":
            self._do_action("stop", service)
        else:
            self._do_action("start", service)

    def _toggle_autostart(self):
        service = self._selected_service()
        if not service:
            return
        info = self._get_service_info(service)
        if info is None:
            return
        if info["enabled"]:
            self._do_action("disable", service)
        else:
            self._do_action("enable", service)

    def _show_logs_current(self):
        service = self._selected_service()
        if service:
            self._show_logs(service)

    def _on_snapshot(self, services):
        self._services = services
        self._render()

    def _render(self):
        text = self.filter_edit.text().strip().lower()
        rows = [
            s for s in self._services
            if not text or text in s["name"].lower() or text in s["description"].lower()
        ]
        rows.sort(key=lambda x: (x["active"] != "active", x["name"]))

        scroll = self.table.verticalScrollBar().value()
        selected = self._selected_service()

        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))

        for i, s in enumerate(rows):
            name_item = QTableWidgetItem(s["name"])
            name_item.setData(Qt.UserRole, s["name"])

            load_item = QTableWidgetItem(s["load"])
            load_item.setTextAlignment(Qt.AlignCenter)

            active_item = QTableWidgetItem(s["active"])
            active_item.setTextAlignment(Qt.AlignCenter)
            if s["active"] == "active":
                active_item.setForeground(Qt.green)
            elif s["active"] == "failed":
                active_item.setForeground(Qt.red)
            else:
                active_item.setForeground(Qt.gray)

            sub_item = QTableWidgetItem(s["sub"])
            sub_item.setTextAlignment(Qt.AlignCenter)

            enabled_item = QTableWidgetItem("yes" if s["enabled"] else "no")
            enabled_item.setTextAlignment(Qt.AlignCenter)

            desc_item = QTableWidgetItem(s["description"])

            self.table.setItem(i, 0, name_item)
            self.table.setItem(i, 1, load_item)
            self.table.setItem(i, 2, active_item)
            self.table.setItem(i, 3, sub_item)
            self.table.setItem(i, 4, enabled_item)
            self.table.setItem(i, 5, desc_item)

        self.table.setSortingEnabled(True)
        self.table.verticalScrollBar().setValue(scroll)

        if selected:
            for i in range(self.table.rowCount()):
                if self.table.item(i, 0).data(Qt.UserRole) == selected:
                    self.table.selectRow(i)
                    break

        self.footer_lbl.setText(
            f"{len(rows)} of {len(self._services)} services shown"
        )

    def _selected_service(self):
        sel = self.table.selectedItems()
        if not sel:
            return None
        return self.table.item(sel[0].row(), 0).data(Qt.UserRole)

    def _get_service_info(self, name):
        for s in self._services:
            if s["name"] == name:
                return s
        return None

    def _show_context_menu(self, pos):
        index = self.table.indexAt(pos)
        if not index.isValid():
            return
        self.table.selectRow(index.row())
        service = self._selected_service()
        if not service:
            return

        info = self._get_service_info(service)
        if info is None:
            return

        menu = QMenu(self)
        actions = {}

        if info["active"] == "active":
            actions[menu.addAction("Stop")] = "stop"
            actions[menu.addAction("Restart")] = "restart"
        else:
            actions[menu.addAction("Start")] = "start"
            if info["active"] == "failed":
                actions[menu.addAction("Restart")] = "restart"

        menu.addSeparator()

        if info["enabled"]:
            actions[menu.addAction("Disable Autostart")] = "disable"
        else:
            actions[menu.addAction("Enable Autostart")] = "enable"

        menu.addSeparator()
        logs_action = menu.addAction("Show Logs")

        chosen = menu.exec_(self.table.viewport().mapToGlobal(pos))
        if chosen is None:
            return
        if chosen == logs_action:
            self._show_logs(service)
        elif chosen in actions:
            self._do_action(actions[chosen], service)

    def _do_action(self, action, service):
        if self._action_worker and self._action_worker.isRunning():
            QMessageBox.information(
                self, "Busy", "Another action is in progress. Please wait."
            )
            return

        if action in DESTRUCTIVE_ACTIONS:
            confirm = QMessageBox.question(
                self, f"Confirm {action}",
                f"Run '{action}' on {service}?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if confirm != QMessageBox.Yes:
                return

        self._wait_dialog = WaitDialog(
            f"Running '{action}' on {service}\u2026", self
        )
        self._wait_dialog.show()

        self._action_worker = ActionWorker(action, service, self)
        self._action_worker.finished.connect(
            lambda ok, msg: self._on_action_finished(action, service, ok, msg)
        )
        self._action_worker.start()

    def _close_wait_dialog(self):
        if self._wait_dialog is not None:
            self._wait_dialog.hide()
            self._wait_dialog.deleteLater()
            self._wait_dialog = None

    def _on_action_finished(self, action, service, ok, msg):
        self._close_wait_dialog()
        if not ok:
            QMessageBox.warning(
                self, "Action Failed",
                f"'{action}' on {service} failed:\n{msg}"
            )
        self._worker.request_refresh()

    def _show_logs_selected(self, index):
        service = self.table.item(index.row(), 0).data(Qt.UserRole)
        self._show_logs(service)

    def _show_logs(self, service):
        dlg = ServiceLogDialog(service, self)
        dlg.exec_()

    def _add_to_autostart(self):
        dlg = AddAutostartDialog(self)
        if dlg.exec_() != QDialog.Accepted:
            return
        service = dlg.selected_service()
        if not service:
            return

        if self._action_worker and self._action_worker.isRunning():
            QMessageBox.information(
                self, "Busy", "Another action is in progress. Please wait."
            )
            return

        self._wait_dialog = WaitDialog(
            f"Enabling autostart for {service}\u2026", self
        )
        self._wait_dialog.show()

        self._action_worker = ActionWorker("enable", service, self)
        self._action_worker.finished.connect(
            lambda ok, msg: self._on_action_finished("enable", service, ok, msg)
        )
        self._action_worker.start()

    def stop(self):
        self._close_wait_dialog()
        self._worker.stop()
        if self._action_worker and self._action_worker.isRunning():
            self._action_worker.wait(2000)
