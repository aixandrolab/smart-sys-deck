import json
import subprocess
import shutil


def _run_systemctl(args, timeout=10):
    try:
        return subprocess.run(
            ["systemctl"] + args,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None


def list_services():
    result = _run_systemctl(
        ["list-units", "--type=service", "--all", "--output=json", "--no-pager"]
    )
    if result is None or result.returncode != 0:
        return []
    try:
        units = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []

    services = []
    for u in units:
        services.append({
            "name": u.get("unit", ""),
            "load": u.get("load", ""),
            "active": u.get("active", ""),
            "sub": u.get("sub", ""),
            "description": u.get("description", ""),
        })
    return services


def list_enabled_services():
    result = _run_systemctl(
        ["list-unit-files", "--type=service", "--state=enabled", "--no-legend", "--no-pager"]
    )
    enabled = set()
    if result and result.returncode == 0:
        for line in result.stdout.splitlines():
            parts = line.split()
            if parts:
                enabled.add(parts[0])
    return enabled


def list_all_service_files():
    result = _run_systemctl(
        ["list-unit-files", "--type=service", "--no-legend", "--no-pager"]
    )
    units = []
    if result and result.returncode == 0:
        for line in result.stdout.splitlines():
            parts = line.split()
            if parts:
                units.append({
                    "name": parts[0],
                    "state": parts[1] if len(parts) > 1 else "",
                })
    return units


def service_action(action, service_name):
    if shutil.which("pkexec") is None:
        return False, "pkexec not found"
    try:
        result = subprocess.run(
            ["pkexec", "systemctl", action, service_name],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            return True, ""
        return False, result.stderr.strip() or f"exit code {result.returncode}"
    except subprocess.TimeoutExpired:
        return False, "Operation timed out"
    except Exception as exc:
        return False, str(exc)


def get_service_logs(service_name, lines=300):
    try:
        result = subprocess.run(
            ["journalctl", "-u", service_name, "-n", str(lines), "--no-pager"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.stdout or "(no log entries)"
    except Exception as exc:
        return f"Failed to read logs: {exc}"
