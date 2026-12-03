
import psutil
import platform


class SystemMonitor:

    def get_cpu_usage(self):
        return psutil.cpu_percent(interval=None)

    def get_ram_usage(self):
        memory = psutil.virtual_memory()
        return {
            "percent": memory.percent,
            "used": round(memory.used / (1024 ** 3), 2),
            "total": round(memory.total / (1024 ** 3), 2)
        }

    def get_battery_status(self):
        battery = psutil.sensors_battery()

        if battery is None:
            return {
                "available": False,
                "percent": None,
                "plugged": None
            }

        return {
            "available": True,
            "percent": battery.percent,
            "plugged": battery.power_plugged
        }

    def get_system_info(self):
        return {
            "processor": platform.processor() or platform.machine(),
            "system": platform.system(),
            "release": platform.release()
        }


if __name__ == "__main__":
    monitor = SystemMonitor()

    print("CPU Usage:", monitor.get_cpu_usage(), "%")
    print("RAM Usage:", monitor.get_ram_usage())
    print("Battery:", monitor.get_battery_status())
    print("System:", monitor.get_system_info())
