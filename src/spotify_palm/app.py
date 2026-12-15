"""Headless helper. Private stdin/stdout pipe, no HTTP server or telemetry."""
import json
import os
import queue
import sys
import threading
import time

from .camera import Camera
from .gesture import GestureGate
from .protocol import Lease, parse_command
from .spotify import inspect_sessions, run_operation, toggle_spotify
from .volume import change_volume, read_volume


def main():
    sys.coinit_flags = 0  # MTA, before comtypes initializes COM on this thread.
    import comtypes  # noqa: F401
    commands = queue.Queue(maxsize=16)
    quit_event = threading.Event()
    disable = threading.Event()
    lease = Lease(time.monotonic())
    output_lock = threading.Lock()
    camera = None
    active = False
    status = "Abre Spotify de escritorio y reproduce en Este equipo. Cámara apagada."
    volume = None
    progress = 0
    hint = ""

    def emit(**data):
        try:
            with output_lock:
                print(json.dumps(data, ensure_ascii=True), flush=True)
        except (BrokenPipeError, OSError):
            quit_event.set()
            disable.set()

    def reader():
        while not quit_event.is_set():
            line = sys.stdin.readline(4097)
            if not line:
                quit_event.set()
                disable.set()
                return
            try:
                command = parse_command(line)
                now = time.monotonic()
                if command["cmd"] == "heartbeat":
                    lease.beat(now)
                    continue
                if command["cmd"] in {"stop", "quit"}:
                    disable.set()  # Cancel even if media/camera call is pending.
                if command["cmd"] == "quit":
                    quit_event.set()
                    return
                commands.put_nowait((now, command))
            except (ValueError, queue.Full):
                emit(event="warning", message="Comando inválido o cola ocupada; no ejecutado.")

    def watchdog():
        while not quit_event.wait(0.5):
            if lease.expired(time.monotonic()):
                disable.set()
                quit_event.set()
                break
        # A buggy camera driver can block read/release. Terminate only our helper.
        time.sleep(3)
        os._exit(0)

    threading.Thread(target=reader, daemon=True).start()
    threading.Thread(target=watchdog, daemon=True).start()
    try:
        volume = read_volume()
    except Exception:
        pass  # Spotify may not be open yet. No fallback to system volume.
    emit(event="ready", version="0.1.0")
    last_state = 0.0
    try:
        while not quit_event.is_set():
            began = time.monotonic()
            if disable.is_set() and active:
                camera.close()
                active = False
                progress = 0
                status = "Cámara apagada."
            try:
                issued, command = commands.get_nowait()
            except queue.Empty:
                command = None
            if command and began - issued <= 2.0:
                try:
                    cmd = command["cmd"]
                    if cmd == "start" and not active:
                        status = "Comprobando Spotify y cargando modelo local…"
                        emit(event="state", active=False, busy=True, status=status, progress=0, volume=volume)
                        run_operation(inspect_sessions)
                        if camera is None:
                            import cv2
                            import mediapipe as mp
                            camera = Camera(cv2, lambda: mp.solutions.hands.Hands(
                                max_num_hands=2, model_complexity=0,
                                min_detection_confidence=0.75, min_tracking_confidence=0.75))
                        # Stop requests arriving while imports ran must win over start.
                        if not disable.is_set() and not quit_event.is_set():
                            camera.open(command.get("camera", 0))
                            active = True
                            status = "Cámara activa. Retira las manos antes del primer gesto."
                        else:
                            status = "Inicio cancelado. Pulsa Activar de nuevo."
                            disable.clear()
                    elif cmd == "stop":
                        if camera:
                            camera.close()
                        active = False
                        progress = 0
                        disable.clear()
                        status = "Cámara apagada."
                    elif cmd == "toggle" and not disable.is_set():
                        status = run_operation(toggle_spotify)
                        if camera:
                            camera.gate = GestureGate()
                    elif cmd == "volume" and not disable.is_set():
                        volume = change_volume(value=command["value"] / 100)
                        if camera:
                            camera.gate = GestureGate()
                        status = "Volumen de sesión Spotify: %d%%" % volume
                except Exception as exc:
                    if camera:
                        camera.close()
                    active = False
                    progress = 0
                    status = "Error: " + (str(exc) or type(exc).__name__)
            if active and not disable.is_set() and not quit_event.is_set():
                try:
                    gesture, hint, progress = camera.sample(time.monotonic())
                    if gesture and not disable.is_set() and not lease.expired(time.monotonic()):
                        if gesture == "toggle":
                            status = run_operation(toggle_spotify)
                        else:
                            volume = change_volume(delta=0.05 if gesture == "up" else -0.05)
                            status = "Volumen de sesión Spotify: %d%%. Retira la mano." % volume
                except Exception as exc:
                    camera.close()
                    active = False
                    progress = 0
                    status = "Gestos detenidos: " + (str(exc) or type(exc).__name__)
            now = time.monotonic()
            if now - last_state >= 0.2:
                emit(event="state", active=active, busy=False, status=status,
                     hint=hint if active else "", progress=progress, volume=volume)
                last_state = now
            quit_event.wait(max(0, 1 / 15 - (time.monotonic() - began)))
    finally:
        if camera:
            camera.close()
        emit(event="stopped", active=False)
