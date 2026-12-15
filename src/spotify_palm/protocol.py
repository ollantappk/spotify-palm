"""Small bounded protocol and lifecycle state, independently testable."""
import json
import math


def parse_command(line):
    if len(line) > 4096:
        raise ValueError("Command too long")
    obj = json.loads(line)
    if not isinstance(obj, dict):
        raise ValueError("Expected object")
    cmd = obj.get("cmd")
    if cmd not in {"heartbeat", "start", "stop", "toggle", "volume", "quit"}:
        raise ValueError("Unknown command")
    if cmd == "start":
        value = obj.get("camera", 0)
        if type(value) is not int or not 0 <= value <= 9:
            raise ValueError("Invalid camera")
    if cmd == "volume":
        value = obj.get("value")
        if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 100:
            raise ValueError("Invalid volume")
    return obj


class Lease:
    def __init__(self, now, timeout=8.0):
        self.last = now
        self.timeout = timeout

    def beat(self, now):
        self.last = now

    def expired(self, now):
        return now - self.last > self.timeout
