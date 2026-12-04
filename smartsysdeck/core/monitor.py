import time
import psutil


class SystemMonitor:
    def __init__(self):
        psutil.cpu_percent(percpu=True)
        self._prev_net = psutil.net_io_counters()
        self._prev_time = time.time()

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
        }
