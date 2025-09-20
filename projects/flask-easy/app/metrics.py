# app/metrics.py
class Metrics:
    def __init__(self):
        self._logs_processed = 0
        self._notifications_sent = 0

    @property
    def logs_processed(self):
        return self._logs_processed

    @property
    def notifications_sent(self):
        return self._notifications_sent

    def increment_logs_processed(self):
        self._logs_processed += 1