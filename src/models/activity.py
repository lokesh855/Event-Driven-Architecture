class ActivityLog:
    def __init__(self, id, user_id, event_type, timestamp, source_ip, payload):
        self.id = id
        self.user_id = user_id
        self.event_type = event_type
        self.timestamp = timestamp
        self.source_ip = source_ip
        self.payload = payload
