
import psutil
from collections import deque


class PerformanceMonitor:

    def __init__(self, history_limit=60):

        self.history_limit = max(1, history_limit)

        self.cpu_history = deque(maxlen=self.history_limit)
        self.ram_history = deque(maxlen=self.history_limit)

        # Initialize CPU measurement
        psutil.cpu_percent(interval=None)

    def collect_data(self):

        try:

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

        except Exception as error:

            return {
                "cpu": 0,
                "ram": 0,
                "cpu_history": list(self.cpu_history),
                "ram_history": list(self.ram_history),
                "error": str(error)
            }

    def get_history(self):

        return {
            "cpu": list(self.cpu_history),
            "ram": list(self.ram_history)
        }

    def reset_history(self):

        self.cpu_history.clear()
        self.ram_history.clear()
