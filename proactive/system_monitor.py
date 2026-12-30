import psutil
import subprocess
import os

from pathlib import Path


class SystemMonitor:

    def __init__(self):

        print("[SYSTEM MONITOR] Ready.")

    def snapshot(self):

        battery = psutil.sensors_battery()
        memory = psutil.virtual_memory()

        drive = Path(
            os.environ.get("SystemDrive", "C:") + "\\"
        )

        disk = psutil.disk_usage(str(drive))

        return {
            "cpu": {
                "usage": psutil.cpu_percent(interval=1),
                "cores": psutil.cpu_count(logical=True)
            },
            "ram": {
                "usage": memory.percent,
                "total_gb": round(memory.total / 1024**3, 2),
                "available_gb": round(
                    memory.available / 1024**3, 2
                )
            },
            "battery": {
                "percent": battery.percent,
                "plugged": battery.power_plugged
            } if battery else None,
            "disk": {
                "drive": str(drive),
                "usage": disk.percent,
                "free_gb": round(disk.free / 1024**3, 2)
            }
        }

    def gpu_status(self):

        try:

            result = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=name,utilization.gpu,"
                    "temperature.gpu,memory.used,memory.total",
                    "--format=csv,noheader,nounits"
                ],
                capture_output=True,
                text=True,
                timeout=10,
                check=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            devices = []

            for line in result.stdout.strip().splitlines():

                values = [
                    value.strip()
                    for value in line.split(",")
                ]

                if len(values) != 5:
                    continue

                devices.append({
                    "name": values[0],
                    "usage_percent": values[1],
                    "temperature_c": values[2],
                    "memory_used_mb": values[3],
                    "memory_total_mb": values[4]
                })

            return {
                "success": bool(devices),
                "devices": devices
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
