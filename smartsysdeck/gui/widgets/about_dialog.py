from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
)

from smartsysdeck.config import APP_NAME, APP_VERSION

REPO_URL = "https://github.com/aixandrolab/smart-sys-deck"
ISSUES_URL = "https://github.com/aixandrolab/smart-sys-deck/issues"


def _find_avatar():
    root = Path(__file__).resolve().parent.parent.parent.parent
    for rel in ("data/images/avatar.png", "resources/icons/avatar.png"):
        p = root / rel
        if p.exists():
            return str(p)
    return ""


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"About {APP_NAME}")
        self.setObjectName("AboutDialog")
        self.setFixedSize(520, 400)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(8)

        avatar_path = _find_avatar()
        if avatar_path:
            avatar = QLabel()
            avatar.setAlignment(Qt.AlignCenter)
            pix = QPixmap(avatar_path)
            if not pix.isNull():
                avatar.setPixmap(pix.scaled(
                    120, 120,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation,
                ))
                lay.addWidget(avatar)

        title = QLabel(APP_NAME)
        title.setObjectName("Title")
        title.setAlignment(Qt.AlignCenter)
        lay.addWidget(title)

        version = QLabel(f"Version {APP_VERSION}")
        version.setObjectName("Dim")
        version.setAlignment(Qt.AlignCenter)
        lay.addWidget(version)

        lay.addSpacing(8)

        desc = QLabel(
            "A Linux system monitor and task manager.<br>"
            "Live CPU, RAM and network metrics, GPU stats, process control, "
            "systemd services, cron job management and a clean "
            "dark-orange interface.<br><br>"
            "Built with PyQt5 and psutil."
        )
        desc.setAlignment(Qt.AlignCenter)
        desc.setWordWrap(True)
        lay.addWidget(desc)

        lay.addStretch(1)

        repo_lbl = QLabel(
            f'Repository: <a href="{REPO_URL}" '
            f'style="color:#ff8c1a;">{REPO_URL}</a>'
        )
        repo_lbl.setAlignment(Qt.AlignCenter)
        repo_lbl.setTextFormat(Qt.RichText)
        repo_lbl.setOpenExternalLinks(True)
        lay.addWidget(repo_lbl)

        issues_lbl = QLabel(
            f'Report a bug: <a href="{ISSUES_URL}" '
            f'style="color:#ff8c1a;">{ISSUES_URL}</a>'
        )
        issues_lbl.setAlignment(Qt.AlignCenter)
        issues_lbl.setTextFormat(Qt.RichText)
        issues_lbl.setOpenExternalLinks(True)
        lay.addWidget(issues_lbl)

        lay.addSpacing(8)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        lay.addLayout(btn_row)
