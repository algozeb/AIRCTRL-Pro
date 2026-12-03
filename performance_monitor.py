
import psutil
from collections import deque


class PerformanceMonitor:
    def __init__(self, history_limit=60):
        self.history_limit = history_limit

        self.cpu_history = deque(maxlen=history_limit)
        self.ram_history = deque(maxlen=history_limit)

    def collect_data(self):
        cpu_usage = psutil.cpu_percent(interval=None)
        ram_usage = psutil.virtual_memory().percent

        self.cpu_history.append(cpu_usage)
        self.ram_history.append(ram_usage)

        return {
            "cpu": cpu_usage,
            "ram": ram_usage,
            "cpu_history": list(self.cpu_history),
            "ram_history": list(self.ram_history)
        }

    def get_history(self):
        return {
            "cpu": list(self.cpu_history),
            "ram": list(self.ram_history)
        }

    def reset_history(self):
        self.cpu_history.clear()
        self.ram_history.clear()
