import platform
import shutil
import subprocess
import psutil


def _run(cmd, timeout=5):
    try:
        return subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, check=False
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None


def get_distro():
    try:
        with open("/etc/os-release") as f:
            for line in f:
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return platform.system()


def get_kernel():
    return platform.release()


def get_hostname():
    return platform.node()


def get_uptime_str():
    up = int(psutil.boot_time())
    import time
    seconds = int(time.time()) - up
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes = rem // 60
    if days:
        return f"{days}d {hours}h {minutes}m"
    return f"{hours}h {minutes}m"


def get_gpu_info():
    gpus = []

    nvidia_smi = shutil.which("nvidia-smi")
    if nvidia_smi:
        result = _run([
            nvidia_smi,
            "--query-gpu=name,memory.total,memory.used,utilization.gpu",
            "--format=csv,noheader,nounits",
        ])
        if result and result.returncode == 0:
            for line in result.stdout.strip().splitlines():
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 4:
                    gpus.append({
                        "name": parts[0],
                        "mem_total": float(parts[1]),
                        "mem_used": float(parts[2]),
                        "util": float(parts[3]),
                        "vendor": "NVIDIA",
                    })
            if gpus:
                return gpus

    lspci = shutil.which("lspci")
    if lspci:
        result = _run([lspci])
        if result and result.returncode == 0:
            for line in result.stdout.splitlines():
                lower = line.lower()
                if "vga" in lower or "3d controller" in lower or "display" in lower:
                    name = line.split(": ", 1)[-1] if ": " in line else line
                    vendor = "Unknown"
                    if "nvidia" in lower:
                        vendor = "NVIDIA"
                    elif "amd" in lower or "ati" in lower:
                        vendor = "AMD"
                    elif "intel" in lower:
                        vendor = "Intel"
                    gpus.append({
                        "name": name,
                        "mem_total": None,
                        "mem_used": None,
                        "util": None,
                        "vendor": vendor,
                    })
    return gpus


def get_full_system_info():
    return {
        "distro": get_distro(),
        "kernel": get_kernel(),
        "hostname": get_hostname(),
        "uptime": get_uptime_str(),
        "gpus": get_gpu_info(),
    }
