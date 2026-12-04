import os
import sys
from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QMessageBox, QGroupBox
)

from smartsysdeck.config import APP_NAME, APP_VERSION


def _project_root():
    return Path(__file__).resolve().parent.parent.parent.parent


def _find_icon():
    root = _project_root()
    for rel in ("data/images/avatar.png", "resources/icons/avatar.png"):
        p = root / rel
        if p.exists():
            return str(p)
    return ""


def _find_exec():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    script = _project_root() / "app.py"
    return f'"{sys.executable}" "{script}"'


class DesktopEntryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create Desktop Shortcut")
        self.setObjectName("DesktopEntryDialog")
        self.setMinimumWidth(580)
        self.setModal(True)
        self._icon_path = _find_icon()
        self._build_ui()
        self._center()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(12)

        title = QLabel("Create Desktop Shortcut")
        title.setObjectName("Title")
        title.setAlignment(Qt.AlignCenter)
        lay.addWidget(title)

        info_group = QGroupBox("Application Information")
        info_lay = QVBoxLayout(info_group)

        info = QLabel(
            f"<b>Name:</b> {APP_NAME}<br>"
            f"<b>Version:</b> {APP_VERSION}<br>"
            f"<b>Executable:</b> {_find_exec()}<br>"
            f"<b>Icon:</b> {self._icon_path or 'Not found'}"
        )
        info.setTextFormat(Qt.RichText)
        info.setWordWrap(True)
        info_lay.addWidget(info)

        lay.addWidget(info_group)

        options_group = QGroupBox("Create shortcuts in:")
        options_lay = QVBoxLayout(options_group)

        self.app_menu_checkbox = QCheckBox(
            "Application Menu (~/.local/share/applications/)"
        )
        self.app_menu_checkbox.setChecked(True)
        options_lay.addWidget(self.app_menu_checkbox)

        self.desktop_checkbox = QCheckBox("Desktop (~/Desktop/)")
        self.desktop_checkbox.setChecked(True)
        options_lay.addWidget(self.desktop_checkbox)

        lay.addWidget(options_group)

        note = QLabel(
            "After creation, you may need to log out and back in, "
            "or restart your desktop for the entry to appear in the menu."
        )
        note.setObjectName("Dim")
        note.setWordWrap(True)
        lay.addWidget(note)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        create_btn = QPushButton("Create Entry")
        create_btn.setObjectName("Success")
        create_btn.clicked.connect(self._create)
        btn_row.addWidget(create_btn)

        lay.addLayout(btn_row)

    def _center(self):
        parent = self.parent()
        if parent:
            x = parent.x() + (parent.width() - self.width()) // 2
            y = parent.y() + (parent.height() - self.height()) // 2
            self.move(x, y)

    def _content(self):
        icon = self._icon_path or "system-run"
        return (
            "[Desktop Entry]\n"
            "Version=1.0\n"
            "Type=Application\n"
            f"Name={APP_NAME}\n"
            "Comment=Linux system monitor and task manager\n"
            f"Exec={_find_exec()}\n"
            f"Icon={icon}\n"
            "Terminal=false\n"
            "Categories=System;Monitor;\n"
            "StartupNotify=true\n"
            "Keywords=system;monitor;process;service;cron;task;manager;\n"
        )

    def _write(self, directory):
        os.makedirs(directory, exist_ok=True)
        path = os.path.join(directory, "smart-sys-deck.desktop")
        with open(path, "w", encoding="utf-8") as f:
            f.write(self._content())
        os.chmod(path, 0o755)
        return path

    def _create(self):
        if not self.app_menu_checkbox.isChecked() and not self.desktop_checkbox.isChecked():
            QMessageBox.information(
                self, "Nothing Selected",
                "Select at least one location for the shortcut."
            )
            return

        created = []
        errors = []

        if self.app_menu_checkbox.isChecked():
            try:
                created.append(self._write(
                    os.path.expanduser("~/.local/share/applications")
                ))
            except Exception as exc:
                errors.append(str(exc))

        if self.desktop_checkbox.isChecked():
            try:
                created.append(self._write(
                    os.path.expanduser("~/Desktop")
                ))
            except Exception as exc:
                errors.append(str(exc))

        if created and not errors:
            QMessageBox.information(
                self, "Success",
                "Shortcut(s) created:\n\n" + "\n".join(created)
            )
            self.accept()
        elif created and errors:
            QMessageBox.warning(
                self, "Partial Success",
                "Created:\n" + "\n".join(created) +
                "\n\nErrors:\n" + "\n".join(errors)
            )
            self.accept()
        else:
            QMessageBox.critical(
                self, "Error",
                "Failed to create shortcut(s):\n\n" + "\n".join(errors)
            )
