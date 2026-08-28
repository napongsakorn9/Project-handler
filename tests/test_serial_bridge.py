import time

from ai_arm.serial_bridge import SerialBridge


class DummySerial:
    def __init__(self):
        self.sent = []

    @property
    def is_open(self):
        return True

    def write(self, payload):
        self.sent.append(payload)
        return len(payload)

    def flush(self):
        pass


def test_send_status_throttles_duplicate_values():
    bridge = SerialBridge.__new__(SerialBridge)
    bridge.serial_conn = DummySerial()
    bridge.last_sent_status = "LEFT"
    bridge.last_status_at = time.monotonic()

    result = bridge.send_status("left")

    assert result is True
    assert bridge.serial_conn.sent == []
