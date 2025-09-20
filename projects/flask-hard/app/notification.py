import threading

class NotificationSystem:
    def __init__(self):
        self._lock = threading.Lock()
        self.sent_count = 0

    def send_notification(self, log_entry, options=None):
        """Send notification for a log entry.
        Options can include:
          - method: 'email', 'sms', 'console' (default: 'console')
          - recipient: str (email or phone number)
          - message_format: callable to format message
        """
        if options is None:
            options = {}

        method = options.get('method', 'console')
        recipient = options.get('recipient', None)
        message_format = options.get('message_format', None)

        message = log_entry["message"]
        if message_format and callable(message_format):
            message = message_format(log_entry)

        # For demonstration, we just print or simulate sending
        if method == 'email':
            # Simulate sending email
            print(f"Sending email to {recipient}: {message}")
        elif method == 'sms':
            # Simulate sending SMS
            print(f"Sending SMS to {recipient}: {message}")
        else:
            # Default to console output
            print(f"Notification: {message}")

        with self._lock:
            self.sent_count += 1

    def get_sent_count(self):
        with self._lock:
            return self.sent_count

# Singleton instance
notification_system = NotificationSystem()
