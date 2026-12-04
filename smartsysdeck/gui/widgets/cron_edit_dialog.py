from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox,
    QRadioButton, QComboBox, QWidget, QButtonGroup
)

from smartsysdeck.core.cron_manager import validate_schedule


FIELDS = [
    ("minute", "Minute", "0-59, *, */5, 1,2,3 ..."),
    ("hour", "Hour", "0-23, *, */2 ..."),
    ("dom", "Day of month", "1-31, *, */10 ..."),
    ("month", "Month", "1-12, JAN-DEC, * ..."),
    ("dow", "Day of week", "0-6, SUN-SAT, * ..."),
]

PRESETS = [
    ("@reboot", "at system startup"),
    ("@hourly", "every hour, at minute 0"),
    ("@daily", "every day at midnight"),
    ("@midnight", "every day at midnight"),
    ("@weekly", "every Sunday at midnight"),
    ("@monthly", "1st of every month at midnight"),
    ("@yearly", "January 1st at midnight"),
    ("@annually", "January 1st at midnight"),
]


class CronEditDialog(QDialog):
    def __init__(self, job=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Cron Job" if job else "Add Cron Job")
        self.setObjectName("CronEditDialog")
        self.resize(560, 460)
        self._job = job
        self._build_ui()
        if job:
            self._populate(job)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        top_form = QFormLayout()
        top_form.setSpacing(6)
        top_form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)

        self.command_edit = QLineEdit()
        self.command_edit.setPlaceholderText("/usr/bin/echo hello")
        top_form.addRow(QLabel("Command:"), self.command_edit)

        self.comment_edit = QLineEdit()
        self.comment_edit.setPlaceholderText("Optional comment")
        top_form.addRow(QLabel("Comment:"), self.comment_edit)

        root.addLayout(top_form)

        schedule_title = QLabel("Schedule")
        schedule_title.setObjectName("Title")
        root.addWidget(schedule_title)

        mode_row = QHBoxLayout()
        mode_row.setSpacing(12)

        self.preset_radio = QRadioButton("Preset")
        self.preset_radio.setChecked(True)
        self.custom_radio = QRadioButton("Custom")

        mode_group = QButtonGroup(self)
        mode_group.addButton(self.preset_radio)
        mode_group.addButton(self.custom_radio)

        mode_row.addWidget(self.preset_radio)
        mode_row.addWidget(self.custom_radio)
        mode_row.addStretch(1)
        root.addLayout(mode_row)

        self.preset_combo = QComboBox()
        for value, desc in PRESETS:
            self.preset_combo.addItem(f"{value}  \u2014  {desc}", value)
        root.addWidget(self.preset_combo)

        self.custom_group = QWidget()
        custom_form = QFormLayout(self.custom_group)
        custom_form.setContentsMargins(0, 0, 0, 0)
        custom_form.setSpacing(6)
        custom_form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)

        self.fields = {}
        for key, label, hint in FIELDS:
            edit = QLineEdit()
            edit.setPlaceholderText(hint)
            edit.setText("*")
            self.fields[key] = edit
            custom_form.addRow(QLabel(label + ":"), edit)

        root.addWidget(self.custom_group)

        self.preset_radio.toggled.connect(self._on_mode_changed)
        self._on_mode_changed(True)

        root.addStretch(1)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        ok_btn = QPushButton("Save")
        ok_btn.setObjectName("Success")
        ok_btn.clicked.connect(self._validate_and_accept)
        btn_row.addWidget(ok_btn)

        root.addLayout(btn_row)

    def _on_mode_changed(self, preset_checked):
        self.preset_combo.setEnabled(preset_checked)
        self.custom_group.setEnabled(not preset_checked)

    def _populate(self, job):
        self.command_edit.setText(job.get("command", ""))
        self.comment_edit.setText(job.get("comment", ""))
        schedule = job.get("schedule", "* * * * *")

        if schedule.startswith("@"):
            idx = self.preset_combo.findData(schedule)
            if idx >= 0:
                self.preset_combo.setCurrentIndex(idx)
                self.preset_radio.setChecked(True)
                return
        self.custom_radio.setChecked(True)
        parts = schedule.split()
        if len(parts) == 5:
            for key, value in zip(
                ["minute", "hour", "dom", "month", "dow"], parts
            ):
                self.fields[key].setText(value)

    def _build_schedule(self):
        if self.preset_radio.isChecked():
            return self.preset_combo.currentData()
        values = {
            key: (self.fields[key].text().strip() or "*")
            for key, _, _ in FIELDS
        }
        return " ".join([
            values["minute"], values["hour"], values["dom"],
            values["month"], values["dow"],
        ])

    def _validate_and_accept(self):
        command = self.command_edit.text().strip()
        if not command:
            QMessageBox.warning(self, "Validation", "Command cannot be empty.")
            return

        schedule = self._build_schedule()

        try:
            ok, msg = validate_schedule(schedule)
        except Exception as exc:
            QMessageBox.warning(
                self, "Invalid schedule",
                f"Could not validate cron expression:\n{exc}"
            )
            return

        if not ok:
            QMessageBox.warning(self, "Validation", msg)
            return

        self._values = {
            "command": command,
            "comment": self.comment_edit.text().strip(),
            "schedule": schedule,
        }
        self.accept()

    def values(self):
        return getattr(self, "_values", {})
