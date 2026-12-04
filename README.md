# SmartSysDeck <sup>v1.0.0</sup>

---

**A comprehensive Linux system monitor and task manager with a modern dark-orange interface.**

---

[![GitHub release (latest by date)](https://img.shields.io/github/v/release/aixandrolab/smart-sys-deck)](https://github.com/aixandrolab/smart-sys-deck/)
![GitHub top language](https://img.shields.io/github/languages/top/aixandrolab/smart-sys-deck)
[![GitHub](https://img.shields.io/github/license/aixandrolab/smart-sys-deck)](https://github.com/aixandrolab/smart-sys-deck/blob/master/LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/aixandrolab/smart-sys-deck?style=social)](https://github.com/aixandrolab/smart-sys-deck/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/aixandrolab/smart-sys-deck?style=social)](https://github.com/aixandrolab/smart-sys-deck/network/members)

---

**Live CPU, RAM and network metrics, GPU stats, process control, systemd services, cron jobs and desktop integration — all from a single GUI.**

---

## Disclaimer

**By using this software, you agree to the full disclaimer terms.**

**Summary:** Software provided "AS IS" without warranty. You assume all risks
for process termination, service control, cron modification and any other
system-level actions performed through the interface.

**Full legal disclaimer:** See [DISCLAIMER.md](DISCLAIMER.md)

---

## Features

- **Live system metrics** - Per-core CPU, RAM, swap, disk and network
  traffic updated every second
- **GPU monitoring** - VRAM and utilization for NVIDIA cards via
  `nvidia-smi`, device detection for AMD and Intel via `lspci`
- **Process management** - Sortable process table, details dialog,
  working folder shortcut, safe termination with confirmation
- **systemd service control** - Start, stop, restart, enable or disable
  autostart, view journal logs; state-aware context menu
- **Cron job editor** - Add, edit, delete, enable or disable user cron
  jobs through a GUI; preset shortcuts (`@reboot`, `@hourly`, `@daily`,
  `@weekly`, `@monthly`, `@yearly`) plus full custom expressions
- **Desktop integration** - Generates a `.desktop` launcher for the
  application menu, the desktop or both
- **Dark-orange theme** - Consistent styling across all tabs, tables,
  dialogs and menus
- **Keyboard-first workflow** - Hotkeys for every action, context menus
  on every table, and a built-in shortcut reference
- **No root for viewing** - Only actions that genuinely require it
  (systemd unit control) go through `pkexec`

---

![Main Window](data/images/main_window.png)

---

## Installation

### Dependencies

```bash
# Arch Linux
sudo pacman -S python python-pip

# Debian/Ubuntu
sudo apt install python3 python3-pip

# Fedora/RHEL
sudo dnf install python3 python3-pip
```

### Python packages

```bash
pip install -r requirements.txt
```

Required: `psutil`, `PyQt5`, `python-crontab`, `croniter`.

`nvidia-smi` and `journalctl` are used if present; missing them disables
the corresponding features gracefully.

### Setup from Repository

1. **Clone the repository:**

   ```bash
   cd ~
   git clone https://github.com/aixandrolab/smart-sys-deck.git
   cd smart-sys-deck
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Run directly:**

   ```bash
   python app.py
   ```

4. **Create a desktop shortcut (from within the app):**

   - Launch the application
   - Menu: `File -> Create Desktop Shortcut...` or press `Ctrl+Shift+D`
   - Choose Application Menu, Desktop, or both

---

## Quick Start

```bash
# Launch the GUI
python app.py
```

Inside the application:

1. **Check live metrics** on the System Info tab
2. **Sort and filter processes** on the Processes tab
3. **Manage services** on the Services tab
4. **Schedule tasks** on the Cron tab
5. **Install a launcher** via `File -> Create Desktop Shortcut...`

---

## Tabs and Options

| Tab          | Purpose                                                       |
|--------------|---------------------------------------------------------------|
| System Info  | CPU cores, RAM, swap, disk, network, GPU, distro and uptime   |
| Processes    | Sortable process list with details, folder access and kill    |
| Services     | systemd service list with state-aware action menu             |
| Cron         | User crontab editor with preset and custom schedules          |

---

## Usage Examples

### Inspect a process

```text
1. Open the Processes tab
2. Type part of the name or the PID into the filter field
3. Double-click the row to open Process Details
4. Use Open Folder to jump to the working directory
```

### Stop a service safely

```text
1. Open the Services tab
2. Filter the list, right-click a running service
3. Choose Stop (a confirmation dialog appears)
4. Wait for the "Please wait" window to close
5. The table refreshes automatically with the new state
```

### Schedule a daily backup

```text
1. Open the Cron tab
2. Press Ctrl+N
3. Enter the command: /usr/bin/tar -czf /home/user/backup.tgz /home/user/Documents
4. Choose Preset -> @daily
5. Save. The job appears in the table as @daily
```

### Create a desktop shortcut

```text
1. Press Ctrl+Shift+D
2. Tick Application Menu and Desktop
3. Click Create Entry
4. The launcher appears in both locations with the app icon
```

---

## File Structure

```text
smart-sys-deck/
├── app.py                           # Application entry point
├── requirements.txt                  # Python dependencies
├── smartsysdeck/
│   ├── config.py                     # App name, version, colors
│   ├── core/
│   │   ├── monitor.py                # psutil metrics + nvidia-smi
│   │   ├── processes.py              # Process snapshot and folder resolver
│   │   ├── services.py               # systemctl and pkexec helpers
│   │   ├── cron_manager.py           # python-crontab wrapper
│   │   └── system_info.py            # Distro, kernel, GPU detection
│   ├── gui/
│   │   ├── main_window.py            # Main window with tabs and menu
│   │   ├── theme.py                  # Dark-orange QSS
│   │   ├── tabs/
│   │   │   ├── system_tab.py
│   │   │   ├── processes_tab.py
│   │   │   ├── services_tab.py
│   │   │   └── cron_tab.py
│   │   └── widgets/
│   │       ├── core_bar.py
│   │       ├── stat_card.py
│   │       ├── monitor_worker.py
│   │       ├── processes_worker.py
│   │       ├── services_worker.py
│   │       ├── process_detail_dialog.py
│   │       ├── service_log_dialog.py
│   │       ├── add_autostart_dialog.py
│   │       ├── cron_edit_dialog.py
│   │       ├── wait_dialog.py
│   │       ├── user_guide_dialog.py
│   │       ├── about_dialog.py
│   │       └── desktop_entry_dialog.py
│   └── utils/
│       └── format.py                 # Human-readable sizes and rates
├── data/
│   └── images/
│       ├── avatar.png                # Application icon
│       └── main_window.png           # Screenshot (documentation)
├── .gitignore
├── LICENSE
└── README.md
```

---

## How It Works

- **Pure Python 3** with PyQt5 and psutil
- **Background workers** - Each tab runs its own `QThread` that sends
  snapshots to the GUI, so the interface stays responsive while data
  is being collected
- **systemd integration** - Read-only queries use `systemctl` directly;
  state-changing operations go through `pkexec systemctl` so the desktop
  polkit agent handles authentication
- **Cron management** - Powered by `python-crontab` and `croniter`;
  preset aliases such as `@reboot` are stored and displayed verbatim
  even after crontab reloads
- **GPU detection** - `nvidia-smi` is polled live; `lspci` provides
  name-only fallback for AMD and Intel
- **Desktop entry generator** - Emits freedesktop.org-compatible
  `.desktop` files with `Exec` and `Icon` derived from the running
  Python interpreter and the bundled avatar

---

## Security and Safety Notes

- **Service control requires authentication** - Every `systemctl`
  mutation is confirmed and executed through `pkexec`
- **Termination is guarded** - PID 1 and SmartSysDeck itself cannot be
  terminated through the interface
- **Cron edits are limited to the current user** - System-wide crontabs
  are never touched
- **No data collection** - Works fully offline; no telemetry, no
  outbound connections
- **Respects permissions** - The interface shows exactly what the
  underlying `psutil` and `systemctl` calls are allowed to see

---

## Troubleshooting

### Systemd actions do nothing or ask for a password every time

Install a polkit agent for your desktop session. Common packages:

```bash
sudo apt install polkit-gnome   # Debian/Ubuntu
sudo pacman -S polkit-gnome     # Arch
```

### GPU card does not appear

Confirm that `nvidia-smi` works from a terminal. For AMD and Intel
cards only the name is shown; VRAM and utilization require the NVIDIA
driver and the `nvidia-smi` binary.

### Cron jobs do not appear

The Cron tab reads the current user's crontab only. Use `crontab -l`
to verify content. System-level cron files in `/etc/cron.*` are not
displayed.

### Desktop shortcut does not appear in the menu

Run the desktop database update:

```bash
update-desktop-database ~/.local/share/applications/
```

Then log out and back in, or restart your desktop environment.

### `croniter is not installed`

```bash
pip install croniter
```

---

## Author and Repository

- **Author:** [Alexander Suvorov](https://github.com/aixandrolab)
- **GitHub:** [@aixandrolab](https://github.com/aixandrolab)
- **Repository:** [aixandrolab/smart-sys-deck](https://github.com/aixandrolab/smart-sys-deck)
- **License:** BSD 3-Clause

---

## Related Projects

- **Smart Bug Tracker** - Desktop bug tracker for Linux
- **Smart Password Manager** - Local password manager
- **CLI Files Manager** - Command-line file manager
- More tools at [aixandrolab](https://github.com/aixandrolab)

---

## License

*Licensed under [BSD 3-Clause License](LICENSE) - Copyright (c) 2026,
[Alexander Suvorov](https://github.com/aixandrolab)*

---

**Made with care for Linux users who want a full-featured task manager
and system monitor in a single window.**