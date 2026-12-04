import os
import time
import psutil


def resolve_process_folder(pid: int):
    try:
        proc = psutil.Process(pid)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return None

    try:
        cwd = proc.cwd()
        if cwd and os.path.isdir(cwd):
            return cwd
    except (psutil.AccessDenied, psutil.NoSuchProcess, FileNotFoundError, OSError):
        pass

    try:
        exe = proc.exe()
        if exe:
            folder = os.path.dirname(exe)
            if folder and os.path.isdir(folder):
                return folder
    except (psutil.AccessDenied, psutil.NoSuchProcess, FileNotFoundError, OSError):
        pass

    return None


class ProcessMonitor:
    def __init__(self):
        self._prev = {}
        self._ncpu = psutil.cpu_count(logical=True) or 1

    def snapshot(self) -> list:
        now = time.time()
        procs = []
        current = {}

        for proc in psutil.process_iter(
            ["pid", "name", "username", "status", "memory_info",
             "create_time", "cpu_times"]
        ):
            try:
                info = proc.info
                pid = info["pid"]
                ct = info.get("create_time") or 0
                key = (pid, ct)

                cpu_times = info.get("cpu_times")
                if cpu_times is None:
                    continue
                total_cpu = cpu_times.user + cpu_times.system
                current[key] = (total_cpu, now)

                if key in self._prev:
                    prev_cpu, prev_t = self._prev[key]
                    dt = now - prev_t
                    cpu_pct = (
                        (total_cpu - prev_cpu) / dt * 100.0 / self._ncpu
                        if dt > 0 else 0.0
                    )
                    if cpu_pct < 0:
                        cpu_pct = 0.0
                else:
                    cpu_pct = 0.0

                mem = info.get("memory_info")
                procs.append({
                    "pid": pid,
                    "name": info.get("name") or "-",
                    "user": info.get("username") or "-",
                    "status": info.get("status") or "-",
                    "cpu": cpu_pct,
                    "mem_rss": mem.rss if mem else 0,
                    "create_time": ct,
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        self._prev = current
        return procs
