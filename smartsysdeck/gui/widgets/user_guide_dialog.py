from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTextBrowser, QPushButton
)


USER_GUIDE_HTML = """
<h2>SmartSysDeck User Guide</h2>

<p>SmartSysDeck is a lightweight Linux desktop monitor and task manager.
It provides a real-time view of your system, lets you manage processes and
systemd services, and works without root except for actions that genuinely
require it (systemd unit control).</p>

<h3>System Info tab</h3>
<ul>
  <li><b>System</b> card &mdash; distribution, kernel version, hostname, uptime.</li>
  <li><b>GPU</b> card &mdash; name, VRAM usage and utilization. NVIDIA cards
      are polled live via <code>nvidia-smi</code>; AMD/Intel are detected
      via <code>lspci</code> and shown by name only.</li>
  <li><b>CPU</b> panel &mdash; one bar per logical core, two columns,
      values shown to one decimal place.</li>
  <li><b>RAM</b>, <b>Swap</b>, <b>Disk /</b> and <b>Network</b> cards with
      live traffic rates.</li>
  <li>Footer line shows load average and uptime.</li>
</ul>

<h3>Processes tab</h3>
<ul>
  <li>Live list sorted by CPU by default; click a header to change the sort order.</li>
  <li>Filter by process name or PID using the search field.</li>
  <li>Double-click a row to open <b>Process Details</b>.</li>
  <li>Right-click a row for: Process Details, Open Working Folder,
      End Process, Copy PID, Copy Name.</li>
  <li><b>End Process</b> asks for confirmation and sends SIGTERM.
      PID 1 and SmartSysDeck itself are protected from termination.</li>
  <li>Kernel threads such as <code>kworker/*</code> have no command line
      or working folder &mdash; that is expected behaviour, not an error.</li>
</ul>

<h3>Services tab</h3>
<ul>
  <li>Lists all systemd service units with <b>active</b> state and
      <b>autostart</b> status.</li>
  <li>Right-click a service: the menu adapts to its current state &mdash;
      Start / Stop, Enable / Disable Autostart, Restart, Show Logs.</li>
  <li>State-changing actions run through <code>pkexec</code>, so your
      desktop's polkit dialog will ask for a password once per action.</li>
  <li><b>Add to Autostart</b> button opens a picker with all service units
      that are not yet enabled for boot.</li>
  <li><b>Show Logs</b> reads the last 300 entries via
      <code>journalctl -u &lt;service&gt;</code>.</li>
</ul>

<h3>Menu, status bar and hotkeys</h3>
<ul>
  <li>The status bar shows live CPU and RAM percentages.</li>
  <li>Use <b>View</b> or <b>Ctrl+1/2/3</b> to switch tabs.</li>
  <li>Press <b>F1</b> for this guide, <b>Shift+F1</b> for the keyboard
      shortcut reference.</li>
</ul>

<h3>Notes and limitations</h3>
<ul>
  <li>Refresh interval: 1&nbsp;s for system metrics, 2&nbsp;s for
      the process list, 5&nbsp;s for services.</li>
  <li>Systemd actions require an active polkit agent in your desktop
      session. On minimal window managers, install <code>polkit-gnome</code>
      or similar.</li>
  <li>GPU live metrics need the NVIDIA proprietary driver.</li>
  <li>RAM percentage is based on <code>psutil.virtual_memory().percent</code>
      (available memory), which may differ slightly from <code>htop</code>'s
      calculation.</li>
</ul>

<p style="color:#a89a8c;margin-top:16px;">
Source code and issue tracker:
<a href="https://github.com/aixandrolab/smart-sys-deck" style="color:#ff8c1a;">github.com/aixandrolab/smart-sys-deck</a>
</p>
"""


class UserGuideDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("User Guide")
        self.setObjectName("UserGuideDialog")
        self.resize(780, 640)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setHtml(USER_GUIDE_HTML)
        lay.addWidget(browser, 1)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        lay.addLayout(btn_row)
