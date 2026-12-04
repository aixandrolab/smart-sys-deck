from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTextBrowser, QPushButton
)


USER_GUIDE_HTML = """
<h2>SmartSysDeck User Guide</h2>

<p>SmartSysDeck is a lightweight Linux desktop monitor and task manager.
It provides a real-time view of your system, lets you manage processes
and systemd services, schedule cron jobs, and works without root except
for actions that genuinely require it.</p>

<h3>System Info tab</h3>
<ul>
  <li><b>System</b> card &mdash; distribution, kernel version, hostname,
      uptime.</li>
  <li><b>GPU</b> card &mdash; name, VRAM usage and utilization. NVIDIA cards
      are polled live via <code>nvidia-smi</code>; AMD and Intel are
      detected via <code>lspci</code> and shown by name.</li>
  <li><b>CPU</b> panel &mdash; one bar per logical core, two columns,
      values shown to one decimal place.</li>
  <li><b>RAM</b>, <b>Swap</b>, <b>Disk /</b> and <b>Network</b> cards with
      live traffic rates.</li>
  <li>Footer line shows load average and uptime.</li>
</ul>

<h3>Processes tab</h3>
<ul>
  <li>Live list sorted by CPU by default; click a header to change
      the sort order.</li>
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
      Start, Stop, Restart, Enable or Disable Autostart, Show Logs.</li>
  <li>State-changing actions run through <code>pkexec</code>, so your
      desktop polkit agent will ask for a password once per action.</li>
  <li><b>Add to Autostart</b> button opens a picker with all service
      units that are not yet enabled for boot.</li>
  <li><b>Show Logs</b> reads the last 300 entries via
      <code>journalctl -u &lt;service&gt;</code>.</li>
</ul>

<h3>Cron tab</h3>
<ul>
  <li>Lists all jobs in your user crontab with schedule, command and
      comment.</li>
  <li>All actions are available via right-click or hotkeys &mdash;
      there are no toolbar buttons.</li>
  <li><b>Add Job</b> (<b>Ctrl+N</b>) opens the editor. Choose
      <b>Preset</b> for shortcuts like <code>@reboot</code>,
      <code>@hourly</code>, <code>@daily</code>, <code>@weekly</code>,
      <code>@monthly</code>, <code>@yearly</code>, or <b>Custom</b>
      to fill the five cron fields manually.</li>
  <li><b>Edit</b> (<b>Ctrl+E</b>), <b>Delete</b> (<b>Delete</b>),
      <b>Enable or Disable</b> (<b>Ctrl+T</b>) work on the selected
      job. Refresh with <b>F5</b>.</li>
  <li>Presets map back to their aliases even after crontab reloads
      and rewrites the entry.</li>
</ul>

<h3>Menu, status bar and hotkeys</h3>
<ul>
  <li>Status bar shows live CPU and RAM percentages.</li>
  <li><b>File &rarr; Create Desktop Shortcut</b> (<b>Ctrl+Shift+D</b>)
      installs a <code>.desktop</code> launcher to the application menu
      and/or your desktop, using the application icon.</li>
  <li>Use <b>View</b> or <b>Ctrl+1/2/3/4</b> to switch tabs.</li>
  <li><b>F1</b> opens this guide; <b>Shift+F1</b> shows the keyboard
      shortcut reference; <b>Help &rarr; About</b> shows version and
      repository links.</li>
</ul>

<h3>Notes and limitations</h3>
<ul>
  <li>Refresh interval: 1 s for system metrics, 2 s for the process
      list, 5 s for services.</li>
  <li>Systemd actions require an active polkit agent in your desktop
      session. On minimal window managers, install
      <code>polkit-gnome</code> or similar.</li>
  <li>GPU live metrics require the NVIDIA proprietary driver.</li>
  <li>RAM percentage is based on <code>psutil.virtual_memory().percent</code>
      (available memory), which may differ slightly from
      <code>htop</code>.</li>
  <li>Cron editing works on the current user's crontab only. System-wide
      cron files and root's crontab are not modified.</li>
</ul>

<p style="color:#a89a8c;margin-top:16px;">
Source code and issue tracker:
<a href="https://github.com/aixandrolab/smart-sys-deck"
style="color:#ff8c1a;">github.com/aixandrolab/smart-sys-deck</a>
</p>
"""


class UserGuideDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("User Guide")
        self.setObjectName("UserGuideDialog")
        self.resize(820, 680)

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
