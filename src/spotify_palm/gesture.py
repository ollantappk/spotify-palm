"""Pure gesture logic: no camera, OS or network dependencies."""
from math import dist


def open_palm(points):
    """Conservative, rotation-independent extension check in normalized XY.

    Four straight fingers plus an extended thumb. Intended for a palm facing
    the camera, not sign language recognition or a safety-critical detector.
    """
    if len(points) != 21:
        return False
    p = [(v.x, v.y) for v in points]
    scale = dist(p[0], p[9])
    if scale < 0.06:
        return False
    for mcp, pip, dip, tip in [(5, 6, 7, 8), (9, 10, 11, 12),
                               (13, 14, 15, 16), (17, 18, 19, 20)]:
        path = dist(p[mcp], p[pip]) + dist(p[pip], p[dip]) + dist(p[dip], p[tip])
        if dist(p[mcp], p[tip]) < 0.85 * path:
            return False
        if dist(p[0], p[tip]) < dist(p[0], p[pip]) + scale * 0.18:
            return False
    thumb_path = sum(dist(p[a], p[b]) for a, b in [(1, 2), (2, 3), (3, 4)])
    return (dist(p[1], p[4]) > 0.85 * thumb_path
            and dist(p[4], p[5]) > scale * 0.55)


def classify(points):
    if open_palm(points):
        return "toggle"
    if len(points) != 21:
        return None
    p = [(v.x, v.y) for v in points]
    scale = dist(p[0], p[9])
    if scale < 0.06:
        return None
    # Thumb up/down: four curled fingers and a straight, mostly vertical thumb.
    if any(dist(p[0], p[tip]) > dist(p[0], p[pip]) * 1.05
           for pip, tip in [(6, 8), (10, 12), (14, 16), (18, 20)]):
        return None
    path = sum(dist(p[a], p[b]) for a, b in [(1, 2), (2, 3), (3, 4)])
    dx, dy = p[4][0] - p[2][0], p[4][1] - p[2][1]
    if (dist(p[1], p[4]) < 0.85 * path or abs(dy) < 0.55 * scale
            or abs(dx) > abs(dy) * 0.65):
        return None
    return "up" if dy < 0 else "down"


class GestureGate:
    """Continuous hold, one action, then require an empty frame for 0.7 s.

    Starts locked: the user must first remove their hand. Tracking loss shorter
    than release_seconds cannot re-arm. A long frame gap resets the hold.
    """
    def __init__(self, hold_seconds=1.2, release_seconds=0.7):
        self.hold_seconds = hold_seconds
        self.release_seconds = release_seconds
        self.armed = False
        self.hold_start = None
        self.absent_start = None
        self.last_time = None
        self.candidate = None

    def update(self, palm, hand_present, now):
        if palm != self.candidate:
            self.hold_start = None
            self.candidate = palm
        if self.last_time is not None and now - self.last_time > 0.5:
            self.hold_start = None
            self.absent_start = None
        self.last_time = now
        if not hand_present:
            self.hold_start = None
            if self.absent_start is None:
                self.absent_start = now
            if now - self.absent_start >= self.release_seconds:
                self.armed = True
            return False
        self.absent_start = None
        if not self.armed or not palm:
            self.hold_start = None
            return False
        if self.hold_start is None:
            self.hold_start = now
        if now - self.hold_start >= self.hold_seconds:
            self.armed = False
            self.hold_start = None
            return True
        return False

    def progress(self, now):
        if self.hold_start is None:
            return 0.0
        return min(1.0, (now - self.hold_start) / self.hold_seconds)
