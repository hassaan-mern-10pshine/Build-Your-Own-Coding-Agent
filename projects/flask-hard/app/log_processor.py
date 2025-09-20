import threading
import queue
import time
from dataclasses import dataclass
import atexit

@dataclass
class Metrics:
    logs_processed: int = 0
    notifications_sent: int = 0

class NotificationManager:
    def __init__(self):
        self.cooldown = {"CRITICAL": 5, "WARNING": 3, "INFO": 1}
        self.last_sent = {}

    def should_notify(self, level: str) -> bool:
        now = time.time()
        last = self.last_sent.get(level, 0)
        if now - last >= self.cooldown[level]:
            self.last_sent[level] = now
            return True
        return False

class LogProcessor:
    def __init__(self):
        self.queues = {level: queue.Queue() for level in ["CRITICAL", "WARNING", "INFO"]}
        self.consumer_threads = []
        self.metrics = Metrics()
        self.lock = threading.Lock()
        self.notification_manager = NotificationManager()
        self.logs_store = {level: [] for level in self.queues}
        self._sentinel = object()
        self._shutdown_event = threading.Event()

        # Start daemon threads
        for level, q in self.queues.items():
            t = threading.Thread(target=self._worker, args=(level, q), daemon=True)
            t.start()
            self.consumer_threads.append(t)

        # Cleanup on exit - MOVED TO END
        atexit.register(self.shutdown)

    def _worker(self, level, q):
        while not self._shutdown_event.is_set():
            try:
                log = q.get(timeout=0.5)
            except queue.Empty:
                continue
            if log is self._sentinel:
                break
            self.process_log(log, level)
            q.task_done()

    def enqueue_log(self, log: dict):
        level = log.get("level", "INFO").upper()
        if level not in self.queues:
            level = "INFO"
        
        # Process metrics immediately (this is correct)
        with self.lock:
            self.metrics.logs_processed += 1
            self.logs_store[level].append(log)
            if self.notification_manager.should_notify(level):
                self.metrics.notifications_sent += 1
        
        # Put in queue for worker thread
        self.queues[level].put(log)

    def process_log(self, log: dict, level="INFO"):
        with self.lock:
            self.metrics.logs_processed += 1
            self.logs_store[level].append(log)
            if self.notification_manager.should_notify(level):
                self.metrics.notifications_sent += 1

    def shutdown(self):
        """Stop all threads and cleanup."""
        self._shutdown_event.set()
        
        # Send sentinel to all queues
        for q in self.queues.values():
            q.put(self._sentinel)
        
        # Wait for threads to finish
        for t in self.consumer_threads:
            t.join(timeout=2)
        
        # Clear the list
        self.consumer_threads.clear()

    def get_metrics(self):
        return {
            "logs_processed": self.metrics.logs_processed,
            "notifications_sent": self.metrics.notifications_sent,
            "consumer_threads": len(self.consumer_threads),
        }

    def get_logs(self, level=None):
        if level and level in self.logs_store:
            return self.logs_store[level]
        all_logs = []
        for logs in self.logs_store.values():
            all_logs.extend(logs)
        return all_logs

# Singleton instance
log_processor = LogProcessor()