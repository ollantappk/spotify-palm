"""Windows helper entry point; bundled smoke test does not open the webcam."""
import argparse
import ctypes
import json
import sys
import traceback
from pathlib import Path

sys.coinit_flags = 0


def acquire_instance():
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
    kernel.CreateMutexW.restype = ctypes.c_void_p
    handle = kernel.CreateMutexW(None, False, "Local\\SpotifyPalmHelper-v01")
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error() == 183:
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        kernel.CloseHandle(handle)
        raise RuntimeError("Ya hay otro panel Spotify Palm abierto. Ciérralo y reintenta.")
    return handle  # Kept open until process exit.


def self_test():
    import comtypes
    import cv2
    import mediapipe as mp
    import numpy as np
    import winrt.windows.foundation
    import winrt.windows.foundation.collections
    import winrt.windows.media.control
    from pycaw.pycaw import AudioUtilities
    from spotify_palm.gesture import GestureGate
    from spotify_palm.spotify import get_manager, run_operation
    from spotify_palm.volume import get_sessions
    from unittest.mock import patch
    package = Path(mp.__file__).parent
    for relative in ["modules/hand_landmark/hand_landmark_lite.tflite",
                     "modules/palm_detection/palm_detection_lite.tflite"]:
        if not (package / relative).is_file():
            raise RuntimeError("Bundled model missing: " + relative)
    with patch("socket.socket.connect", side_effect=RuntimeError("Network forbidden in model smoke test")):
        with mp.solutions.hands.Hands(model_complexity=0) as hands:
            result = hands.process(np.zeros((480, 640, 3), dtype=np.uint8))
            assert not result.multi_hand_landmarks
    assert not GestureGate().armed
    report = {"ok": True, "checks": ["WinRT imports", "MediaPipe bundled model inference", "Pycaw/COM imports", "OpenCV"],
              "not_tested": ["physical webcam", "Spotify playback/volume", "After Effects"]}
    async def probe_transport():
        manager = await get_manager()
        return len(list(manager.get_sessions()))
    # Actual read-only API calls catch lazy projection/COM packaging errors.
    # A hosted runner may lack the Windows media/audio services entirely.
    for key, probe in [("media_session_count", lambda: run_operation(probe_transport)),
                       ("audio_session_count", lambda: len(get_sessions()))]:
        try:
            report[key] = probe()
        except (ImportError, AttributeError):
            raise
        except Exception as exc:
            report[key] = "Unavailable on this runner: " + (str(exc) or type(exc).__name__)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test-output", type=Path)
    args = parser.parse_args()
    try:
        if sys.platform != "win32":
            raise RuntimeError("Requiere Windows 10/11 x64.")
        if args.self_test_output:
            args.self_test_output.write_text(json.dumps(self_test(), indent=2), encoding="utf-8")
        else:
            instance = acquire_instance()
            from spotify_palm.app import main
            main()
    except Exception as exc:
        if args.self_test_output:
            args.self_test_output.write_text(json.dumps({"ok": False, "error": traceback.format_exc()}, indent=2), encoding="utf-8")
        else:
            print(json.dumps({"event": "fatal", "message": str(exc) or type(exc).__name__}), flush=True)
        sys.exit(1)
