from datetime import datetime

class LogStorage:
    def __init__(self):
        self._logs = []

    def add_log(self, log_entry):
        # log_entry is dict with keys: timestamp (ISO string), level, message
        self._logs.append(log_entry)

    def get_logs(self, level=None, sort_asc=True):
        filtered = self._logs
        if level:
            level = level.upper()
            filtered = [log for log in filtered if log["level"] == level]
        # Sort by timestamp
        filtered.sort(key=lambda x: x["timestamp"], reverse=not sort_asc)
        return filtered

# Singleton instance
log_storage = LogStorage()
