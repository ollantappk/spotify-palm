"""Spotify process audio-session volume; never endpoint/master volume."""
import math


def choose_audio_session(sessions):
    matches = []
    for session in sessions:
        try:
            process = session.Process
            if process and process.name().casefold() == "spotify.exe" and session.State != 2:
                matches.append(session)
        except (OSError, RuntimeError):
            continue  # Process exited or became inaccessible during enumeration.
    active = [s for s in matches if s.State == 1]
    targets = active or matches
    if not targets:
        raise RuntimeError("Sin sesión de audio local Spotify. Reproduce en Este equipo y usa salida compartida; Spotify Connect/modo exclusivo no son compatibles.")
    if len(targets) != 1:
        raise RuntimeError("Varias sesiones de audio Spotify: cierra instancias/salidas duplicadas. Volumen sin cambios.")
    return targets[0]


def get_sessions():
    from pycaw.pycaw import AudioUtilities, AudioSession
    from pycaw.api.audiopolicy import IAudioSessionControl2
    # Enumerate every active render endpoint, including a non-default Spotify route.
    sessions = []
    for device in AudioUtilities.GetAllDevices(data_flow=0, device_state=1):
        try:
            enum = device.AudioSessionManager.GetSessionEnumerator()
            for i in range(enum.GetCount()):
                control = enum.GetSession(i).QueryInterface(IAudioSessionControl2)
                sessions.append(AudioSession(control))
        except OSError:
            continue  # A device may disappear during enumeration.
    return sessions


def change_volume(value=None, delta=None, sessions=None):
    if (value is None) == (delta is None):
        raise ValueError("Specify a value OR a delta")
    number = float(value if value is not None else delta)
    if not math.isfinite(number):
        raise ValueError("Invalid volume")
    session = choose_audio_session(get_sessions() if sessions is None else sessions)
    control = session.SimpleAudioVolume
    target = number if value is not None else control.GetMasterVolume() + number
    target = max(0.0, min(1.0, target))
    control.SetMasterVolume(target, None)
    actual = float(control.GetMasterVolume())
    if abs(actual - target) > 0.015:
        raise RuntimeError("Spotify no confirmó el volumen solicitado. No se reintentó.")
    return round(actual * 100)


def read_volume():
    session = choose_audio_session(get_sessions())
    return round(float(session.SimpleAudioVolume.GetMasterVolume()) * 100)
