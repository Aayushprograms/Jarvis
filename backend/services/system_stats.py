import psutil
import time


try:
    _last_net = psutil.net_io_counters()
except Exception:
    _last_net = None
_last_time = time.time()


def get_system_stats() -> dict:
    global _last_net, _last_time

    now = time.time()
    elapsed = max(now - _last_time, 0.001)
    _last_time = now

    down = 0
    up = 0
    connected = False
    try:
        net = psutil.net_io_counters()
        if _last_net is not None:
            down = max(0, (net.bytes_recv - _last_net.bytes_recv) / elapsed)
            up = max(0, (net.bytes_sent - _last_net.bytes_sent) / elapsed)
        _last_net = net
        connected = any(item.isup for item in psutil.net_if_stats().values())
    except Exception:
        pass

    try:
        battery = psutil.sensors_battery()
    except Exception:
        battery = None

    try:
        disk_percent = psutil.disk_usage("C:\\").percent
    except Exception:
        try:
            disk_percent = psutil.disk_usage("/").percent
        except Exception:
            disk_percent = 0

    processes = []
    try:
        for process in psutil.process_iter(["pid", "name"]):
            try:
                processes.append(process.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
            if len(processes) >= 12:
                break
    except Exception:
        processes = []

    try:
        cpu = psutil.cpu_percent(interval=None)
    except Exception:
        cpu = 0

    try:
        ram = psutil.virtual_memory().percent
    except Exception:
        ram = 0

    return {
        "cpu": cpu,
        "ram": ram,
        "disk": disk_percent,
        "battery": battery.percent if battery else None,
        "plugged": battery.power_plugged if battery else None,
        "network": {
            "download_bps": round(down),
            "upload_bps": round(up),
            "connected": connected,
        },
        "processes": processes,
    }
