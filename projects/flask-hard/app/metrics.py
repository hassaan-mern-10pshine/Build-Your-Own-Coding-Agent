from threading import Lock

class Metrics:
    def __init__(self):
        self._lock = Lock()
        self.logs_processed = 0
        self.notifications_sent = 0

    def increment_logs_processed(self, count=1):
        with self._lock:
            self.logs_processed += count

    def increment_notifications_sent(self, count=1):
        with self._lock:
            self.notifications_sent += count

    def get_metrics(self):
        with self._lock:
            return {
                "logs_processed": self.logs_processed,
                "notifications_sent": self.notifications_sent
            }

# Singleton instance
metrics = Metrics()
