"""Run the real packaged process: ready/heartbeat/EOF; no camera or Spotify."""
import json
import queue
import subprocess
import sys
import threading
import time

exe = sys.argv[1]
p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
events = queue.Queue()
def read():
    for line in p.stdout:
        events.put(json.loads(line))
threading.Thread(target=read,daemon=True).start()
try:
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        p.stdin.write('{"cmd":"heartbeat"}\n'); p.stdin.flush()
        try:
            event = events.get(timeout=1)
            if event.get("event") == "fatal": raise RuntimeError(event)
            if event.get("event") == "ready": break
        except queue.Empty: pass
    else: raise RuntimeError("No ready event")
    # Duplicate panels cannot run a second recognizer or double-trigger gestures.
    duplicate = subprocess.run([exe], input="", capture_output=True, text=True,
                               encoding="utf-8", timeout=10)
    assert duplicate.returncode == 1, duplicate.stdout
    assert "otro panel" in json.loads(duplicate.stdout)["message"]
    # Exercise actual WinRT operation path on the runner (normally no Spotify).
    p.stdin.write('{"cmd":"heartbeat"}\n{ "cmd":"toggle" }\n'); p.stdin.flush()
    time.sleep(1)
    p.stdin.close()
    assert p.wait(timeout=10) == 0
    print("Packaged helper ready, single-instance guard and clean EOF shutdown: passed")
finally:
    if p.poll() is None: p.kill()
