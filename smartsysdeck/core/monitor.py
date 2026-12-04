import shutil
import subprocess
import time
import psutil


def _get_nvidia_stats():
    nvidia_smi = shutil.which("nvidia-smi")
    if not nvidia_smi:
        return None
    try:
        result = subprocess.run(
            [
                nvidia_smi,
                "--query-gpu=name,memory.total,memory.used,utilization.gpu",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError):
        return None
    if result.returncode != 0:
        return None
    gpus = []
    for line in result.stdout.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 4:
            try:
                gpus.append({
                    "name": parts[0],
                    "mem_total": float(parts[1]),
                    "mem_used": float(parts[2]),
                    "util": float(parts[3]),
                })
            except ValueError:
                continue
    return gpus if gpus else None


class SystemMonitor:
    def __init__(self):
        psutil.cpu_percent(percpu=True)
        self._prev_net = psutil.net_io_counters()
        self._prev_time = time.time()
        self._gpu_stats = _get_nvidia_stats()
        self._has_nvidia = self._gpu_stats is not None
        self._gpu_tick = 0

    def snapshot(self) -> dict:
        now = time.time()
        dt = max(now - self._prev_time, 1e-6)

        per_core = psutil.cpu_percent(percpu=True)
        cpu_total = sum(per_core) / len(per_core) if per_core else 0.0
        freq = psutil.cpu_freq()

        vm = psutil.virtual_memory()
        swap = psutil.swap_memory()

        net = psutil.net_io_counters()
        sent_rate = (net.bytes_sent - self._prev_net.bytes_sent) / dt
        recv_rate = (net.bytes_recv - self._prev_net.bytes_recv) / dt
        self._prev_net = net
        self._prev_time = now

        disk = psutil.disk_usage("/")

        if self._has_nvidia:
            self._gpu_tick += 1
            if self._gpu_tick % 3 == 0:
                stats = _get_nvidia_stats()
                if stats:
                    self._gpu_stats = stats

        return {
            "cpu": {
                "per_core": per_core,
                "total": cpu_total,
                "freq_mhz": freq.current if freq else None,
                "cores": len(per_core),
            },
            "ram": {
                "percent": vm.percent,
                "used": vm.used,
                "total": vm.total,
            },
            "swap": {
                "percent": swap.percent,
                "used": swap.used,
                "total": swap.total,
            },
            "net": {
                "sent_rate": sent_rate,
                "recv_rate": recv_rate,
                "total_sent": net.bytes_sent,
                "total_recv": net.bytes_recv,
            },
            "disk": {
                "percent": disk.percent,
                "used": disk.used,
                "total": disk.total,
            },
            "loadavg": psutil.getloadavg() if hasattr(psutil, "getloadavg") else (0, 0, 0),
            "uptime": now - psutil.boot_time(),
            "gpus": self._gpu_stats if self._has_nvidia else None,
        }
