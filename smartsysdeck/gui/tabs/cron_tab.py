from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QMessageBox, QHeaderView,
    QMenu, QShortcut
)

from smartsysdeck.core.cron_manager import (
    list_jobs, add_job, update_job, delete_job, set_enabled
)
from smartsysdeck.gui.widgets.cron_edit_dialog import CronEditDialog
from smartsysdeck.gui.widgets.wait_dialog import WaitDialog


class CronActionWorker(QThread):
    finished = pyqtSignal(bool, str)

    def __init__(self, func, *args, parent=None):
        super().__init__(parent)
        self._func = func
        self._args = args

    def run(self):
        try:
            ok, msg = self._func(*self._args)
            self.finished.emit(ok, msg)
        except Exception as exc:
            self.finished.emit(False, str(exc))


class CronTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._jobs = []
        self._worker = None
        self._wait_dialog = None
        self._build_ui()
        self._setup_shortcuts()
        self.refresh()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(8)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(
            ["Enabled", "Schedule", "Command", "Comment"]
        )
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSortingEnabled(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._edit_job)
        self.table.setColumnWidth(0, 70)
        self.table.setColumnWidth(1, 160)
        self.table.setColumnWidth(2, 360)

        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._show_context_menu)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(3, QHeaderView.Stretch)

        lay.addWidget(self.table, 1)

        self.footer_lbl = QLabel("")
        self.footer_lbl.setObjectName("Dim")
        lay.addWidget(self.footer_lbl)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+N"), self, self._add_job)
        QShortcut(QKeySequence("Ctrl+E"), self, self._edit_job)
        QShortcut(QKeySequence("Delete"), self, self._delete_job)
        QShortcut(QKeySequence("Ctrl+T"), self, self._toggle_job)
        QShortcut(QKeySequence("F5"), self, self.refresh)
        QShortcut(QKeySequence("Shift+F10"), self, self._show_menu_at_selection)

    def _selected_index(self):
        sel = self.table.selectedItems()
        if not sel:
            return None
        item = self.table.item(sel[0].row(), 0)
        if item is None:
            return None
        return item.data(Qt.UserRole)

    def _selected_job(self):
        idx = self._selected_index()
        if idx is None:
            return None
        return next((j for j in self._jobs if j["index"] == idx), None)

    def _show_menu_at_selection(self):
        if self.table.rowCount() == 0:
            return
        row = self.table.currentRow()
        if row < 0:
            row = 0
            self.table.selectRow(0)
        rect = self.table.visualItemRect(self.table.item(row, 0))
        self._show_context_menu(rect.center())

    def _show_context_menu(self, pos):
        index = self.table.indexAt(pos)
        menu = QMenu(self)

        edit_act = toggle_act = delete_act = None

        if index.isValid():
            self.table.selectRow(index.row())
            job = self._selected_job()
            if job is not None:
                edit_act = menu.addAction("Edit")
                toggle_label = (
                    "Disable" if job["enabled"] else "Enable"
                )
                toggle_act = menu.addAction(toggle_label)
                menu.addSeparator()
                delete_act = menu.addAction("Delete")
                menu.addSeparator()

        add_act = menu.addAction("Add Job")
        refresh_act = menu.addAction("Refresh")

        chosen = menu.exec_(self.table.viewport().mapToGlobal(pos))
        if chosen is None:
            return
        if chosen == edit_act:
            self._edit_job()
        elif chosen == toggle_act:
            self._toggle_job()
        elif chosen == delete_act:
            self._delete_job()
        elif chosen == add_act:
            self._add_job()
        elif chosen == refresh_act:
            self.refresh()

    def refresh(self):
        try:
            self._jobs = list_jobs()
        except Exception as exc:
            QMessageBox.warning(
                self, "Cron Error", f"Failed to read crontab:\n{exc}"
            )
            self._jobs = []
        self._render()

    def _render(self):
        selected = self._selected_index()

        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(self._jobs))

        for i, job in enumerate(self._jobs):
            enabled_item = QTableWidgetItem("yes" if job["enabled"] else "no")
            enabled_item.setTextAlignment(Qt.AlignCenter)
            if job["enabled"]:
                enabled_item.setForeground(Qt.green)
            else:
                enabled_item.setForeground(Qt.gray)
            enabled_item.setData(Qt.UserRole, job["index"])

            schedule_item = QTableWidgetItem(job["schedule"])
            schedule_item.setTextAlignment(Qt.AlignCenter)

            command_item = QTableWidgetItem(job["command"])
            comment_item = QTableWidgetItem(job["comment"])

            self.table.setItem(i, 0, enabled_item)
            self.table.setItem(i, 1, schedule_item)
            self.table.setItem(i, 2, command_item)
            self.table.setItem(i, 3, comment_item)

        self.table.setSortingEnabled(True)
        self.table.verticalScrollBar().setValue(0)

        if selected is not None:
            for i in range(self.table.rowCount()):
                item = self.table.item(i, 0)
                if item and item.data(Qt.UserRole) == selected:
                    self.table.selectRow(i)
                    break

        self.footer_lbl.setText(
            f"{len(self._jobs)} job(s)   \u00b7   "
            f"Right-click for actions   \u00b7   "
            f"Ctrl+N: add   \u00b7   F5: refresh"
        )

    def _run_action(self, func, *args):
        if self._worker and self._worker.isRunning():
            QMessageBox.information(
                self, "Busy", "Another cron action is in progress."
            )
            return

        self._wait_dialog = WaitDialog("Updating crontab\u2026", self)
        self._wait_dialog.show()

        self._worker = CronActionWorker(func, *args, parent=self)
        self._worker.finished.connect(self._on_action_finished)
        self._worker.start()

    def _on_action_finished(self, ok, msg):
        if self._wait_dialog is not None:
            self._wait_dialog.hide()
            self._wait_dialog.deleteLater()
            self._wait_dialog = None
        if not ok:
            QMessageBox.warning(self, "Cron Action Failed", msg)
        self.refresh()

    def _add_job(self):
        dlg = CronEditDialog(parent=self)
        if dlg.exec_() != CronEditDialog.Accepted:
            return
        v = dlg.values()
        self._run_action(add_job, v["command"], v["schedule"], v["comment"])

    def _edit_job(self, *_):
        job = self._selected_job()
        if job is None:
            QMessageBox.information(
                self, "No Selection", "Select a job first."
            )
            return

        dlg = CronEditDialog(job=job, parent=self)
        if dlg.exec_() != CronEditDialog.Accepted:
            return
        v = dlg.values()
        self._run_action(
            update_job, job["index"], v["command"], v["schedule"], v["comment"]
        )

    def _delete_job(self):
        job = self._selected_job()
        if job is None:
            QMessageBox.information(
                self, "No Selection", "Select a job first."
            )
            return
        reply = QMessageBox.question(
            self, "Delete Cron Job",
            f"Delete this cron job?\n\n{job['schedule']}  {job['command']}\n\n"
            "This cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return
        self._run_action(delete_job, job["index"])

    def _toggle_job(self):
        job = self._selected_job()
        if job is None:
            QMessageBox.information(
                self, "No Selection", "Select a job first."
            )
            return
        self._run_action(set_enabled, job["index"], not job["enabled"])
