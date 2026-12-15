"""Targeted Windows SMTC control. Never sends keyboard/media key events."""
import asyncio
import re


def is_spotify(app_id):
    value = app_id.casefold()
    return value == "spotify.exe" or bool(re.fullmatch(
        r"spotifyab\.spotifymusic_[a-z0-9]+!spotify", value))


def select_spotify(sessions):
    matches = [s for s in sessions if is_spotify(s.source_app_user_model_id)]
    if not matches:
        raise RuntimeError("Spotify no expone una sesión compatible. Abre Spotify de escritorio y reproduce una canción una vez. No se enviaron teclas.")
    if len(matches) != 1:
        raise RuntimeError("Hay varias sesiones de Spotify. Cierra las duplicadas antes de continuar.")
    return matches[0]


async def get_manager():
    from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager
    return await GlobalSystemMediaTransportControlsSessionManager.request_async()


async def inspect_sessions():
    manager = await get_manager()
    sessions = list(manager.get_sessions())
    ids = [s.source_app_user_model_id for s in sessions]
    session = select_spotify(sessions)
    info = session.get_playback_info()
    if not info.controls.is_play_pause_toggle_enabled:
        raise RuntimeError("Spotify está presente, pero no habilita play/pause en esta sesión.")
    return "Compatible: " + session.source_app_user_model_id + "\nSesiones: " + ", ".join(ids)


async def toggle_spotify():
    manager = await get_manager()
    session = select_spotify(list(manager.get_sessions()))
    if not session.get_playback_info().controls.is_play_pause_toggle_enabled:
        raise RuntimeError("Spotify no permite play/pause ahora.")
    accepted = await session.try_toggle_play_pause_async()
    if not accepted:
        raise RuntimeError("Spotify rechazó la solicitud. No se reintentó automáticamente.")
    return "Spotify aceptó play/pause. Retira la mano para rearmar."


def run_operation(operation):
    # Do not retry a timeout: the original request may already have arrived.
    return asyncio.run(asyncio.wait_for(operation(), timeout=5.0))
