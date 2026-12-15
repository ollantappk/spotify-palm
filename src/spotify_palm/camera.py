"""Camera lifecycle. The helper's parent owns this resource."""
from .gesture import GestureGate, classify


class Camera:
    def __init__(self, cv, hands_factory):
        self.cv = cv
        self.hands_factory = hands_factory
        self.cap = None
        self.hands = None
        self.gate = GestureGate()

    def open(self, index):
        self.close()
        try:
            self.cap = self.cv.VideoCapture(index, self.cv.CAP_DSHOW)
            if not self.cap.isOpened():
                raise RuntimeError("Cámara denegada/ocupada/no encontrada. Revisa permisos de cámara para apps de escritorio o elige otro índice.")
            self.cap.set(self.cv.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(self.cv.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(self.cv.CAP_PROP_FPS, 15)
            self.hands = self.hands_factory()
            self.gate = GestureGate()
        except Exception:
            self.close()
            raise

    def sample(self, now):
        try:
            ok, frame = self.cap.read()
            if not ok:
                raise RuntimeError("Cámara desconectada o lectura fallida. Gestos desactivados.")
            frame = self.cv.resize(frame, (640, 480))
            rgb = self.cv.cvtColor(frame, self.cv.COLOR_BGR2RGB)
            found = self.hands.process(rgb).multi_hand_landmarks or []
            gesture = classify(found[0].landmark) if len(found) == 1 else None
            fired = self.gate.update(gesture, bool(found), now)
            hint = "Retira las manos" if not self.gate.armed else "Listo para un gesto"
            if len(found) > 1:
                hint = "Usa solo una mano"
            elif gesture and self.gate.armed:
                hint = {"toggle": "Palma: play/pause", "up": "Pulgar: subir", "down": "Pulgar: bajar"}[gesture]
            return gesture if fired else None, hint, self.gate.progress(now)
        except Exception:
            self.close()
            raise

    def close(self):
        cap, hands = self.cap, self.hands
        self.cap = self.hands = None
        try:
            if cap is not None:
                cap.release()
        finally:
            if hands is not None:
                hands.close()
