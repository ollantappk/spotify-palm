import asyncio
import json
import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch

from spotify_palm.gesture import GestureGate, classify, open_palm
from spotify_palm.protocol import Lease, parse_command
from spotify_palm.spotify import is_spotify, select_spotify, toggle_spotify
from spotify_palm.volume import change_volume, choose_audio_session
from spotify_palm.camera import Camera


def arm(gate, start=0):
    for i in range(10):
        gate.update(None, False, start + i / 10)


class GateTests(unittest.TestCase):
    def test_starts_locked(self):
        g = GestureGate()
        self.assertFalse(any(g.update("toggle", True, i / 10) for i in range(40)))

    def test_one_action_per_hold(self):
        g = GestureGate(); arm(g)
        self.assertEqual(sum(g.update("toggle", True, 1 + i / 10) for i in range(80)), 1)

    def test_short_hold_never_fires(self):
        g = GestureGate(); arm(g)
        self.assertFalse(any(g.update("toggle", True, 1 + i / 10) for i in range(10)))

    def test_tracking_dropout_does_not_rearm(self):
        g = GestureGate(); arm(g)
        for i in range(20): g.update("up", True, 1 + i / 10)
        for i in range(5): g.update(None, False, 3 + i / 10)
        self.assertFalse(any(g.update("up", True, 3.5 + i / 10) for i in range(30)))

    def test_fist_does_not_rearm(self):
        g = GestureGate(); arm(g)
        for i in range(20): g.update("toggle", True, 1 + i / 10)
        for i in range(20): g.update(None, True, 3 + i / 10)
        self.assertFalse(g.armed)

    def test_empty_frames_rearm(self):
        g = GestureGate(); arm(g)
        for i in range(20): g.update("toggle", True, 1 + i / 10)
        arm(g, 3)
        self.assertTrue(g.armed)
        self.assertEqual(sum(g.update("down", True, 4 + i / 10) for i in range(20)), 1)

    def test_switch_gesture_resets_hold(self):
        g = GestureGate(); arm(g)
        for i in range(10): g.update("up", True, 1 + i / 10)
        self.assertFalse(any(g.update("down", True, 2 + i / 10) for i in range(10)))

    def test_long_frame_stall_resets_hold(self):
        g = GestureGate(); arm(g)
        g.update("toggle", True, 1)
        self.assertFalse(g.update("toggle", True, 10))


class LandmarkTests(unittest.TestCase):
    def palm(self):
        p = [NS(x=.5, y=.9) for _ in range(21)]
        for ids, x, top in [((5,6,7,8),.38,.25),((9,10,11,12),.5,.15),
                             ((13,14,15,16),.62,.25),((17,18,19,20),.74,.35)]:
            for j, idx in enumerate(ids): p[idx] = NS(x=x, y=.65-j*(.65-top)/3)
        for i in range(1,5): p[i] = NS(x=.5-.09*i, y=.9-.045*i)
        return p

    def test_palm_and_mirrored_palm(self):
        p = self.palm()
        self.assertEqual(classify(p), "toggle")
        self.assertEqual(classify([NS(x=1-v.x,y=v.y) for v in p]), "toggle")

    def test_small_or_missing_hand_rejected(self):
        self.assertIsNone(classify([]))
        self.assertIsNone(classify([NS(x=0,y=0)]*21))

    def test_curled_finger_not_palm(self):
        p = self.palm(); p[8] = NS(x=.38,y=.85)
        self.assertFalse(open_palm(p))

    def test_thumb_up_and_down(self):
        p = self.palm()
        for pip, tip in [(6,8),(10,12),(14,16),(18,20)]:
            p[tip] = NS(x=p[pip].x, y=.8)
        for i in range(1,5): p[i] = NS(x=.2,y=.8-i*.12)
        self.assertEqual(classify(p), "up")
        self.assertEqual(classify([NS(x=v.x,y=1-v.y) for v in p]), "down")

    def test_horizontal_thumb_not_volume(self):
        p = self.palm()
        for pip, tip in [(6,8),(10,12),(14,16),(18,20)]: p[tip] = NS(x=p[pip].x,y=.8)
        for i in range(1,5): p[i] = NS(x=.5-i*.1,y=.7)
        self.assertIsNone(classify(p))


class SessionTests(unittest.TestCase):
    def test_allowlist(self):
        self.assertTrue(is_spotify("Spotify.exe"))
        self.assertTrue(is_spotify("SpotifyAB.SpotifyMusic_zpdnekdrzrea0!Spotify"))
        for value in ["AfterFX.exe", "chrome.exe", "not-spotify.exe", "myspotifyplayer", "SpotifyAB.fake!Spotify"]:
            self.assertFalse(is_spotify(value))

    def test_select_only_spotify(self):
        ae = NS(source_app_user_model_id="AfterFX.exe")
        sp = NS(source_app_user_model_id="Spotify.exe")
        self.assertIs(select_spotify([ae, sp]), sp)

    def test_missing_and_duplicate_fail(self):
        sp = NS(source_app_user_model_id="Spotify.exe")
        for sessions in [[], [sp, sp]]:
            with self.assertRaises(RuntimeError): select_spotify(sessions)

    def test_toggle_result_and_capability(self):
        class Session:
            source_app_user_model_id = "Spotify.exe"
            enabled = True
            accepted = True
            called = 0
            def get_playback_info(self):
                return NS(controls=NS(is_play_pause_toggle_enabled=self.enabled))
            async def try_toggle_play_pause_async(self):
                self.called += 1
                return self.accepted
        sp = Session()
        async def manager(): return NS(get_sessions=lambda: [sp])
        with patch("spotify_palm.spotify.get_manager", manager):
            self.assertIn("aceptó", asyncio.run(toggle_spotify()))
            sp.accepted = False
            with self.assertRaises(RuntimeError): asyncio.run(toggle_spotify())
            sp.enabled = False
            with self.assertRaises(RuntimeError): asyncio.run(toggle_spotify())
        self.assertEqual(sp.called, 2)


class VolumeTests(unittest.TestCase):
    def session(self, name="Spotify.exe", value=.5, state=1):
        control = Mock()
        control.GetMasterVolume.side_effect = lambda: control.value
        control.value = value
        control.SetMasterVolume.side_effect = lambda value, _: setattr(control,"value",value)
        return NS(Process=NS(name=lambda:name), State=state, SimpleAudioVolume=control)

    def test_changes_spotify_only(self):
        ae, sp = self.session("AfterFX.exe"), self.session()
        self.assertEqual(change_volume(delta=.05, sessions=[ae,sp]), 55)
        ae.SimpleAudioVolume.SetMasterVolume.assert_not_called()

    def test_clamps_volume(self):
        sp = self.session(value=.98)
        self.assertEqual(change_volume(delta=.05,sessions=[sp]), 100)
        self.assertEqual(change_volume(value=-1,sessions=[sp]), 0)

    def test_absent_exclusive_or_duplicate_fails(self):
        for sessions in [[], [self.session("AfterFX.exe")], [self.session(), self.session()]]:
            with self.assertRaises(RuntimeError): change_volume(delta=.05,sessions=sessions)

    def test_prefers_active_route_over_old_inactive(self):
        old, new = self.session(state=0), self.session(state=1)
        self.assertIs(choose_audio_session([old,new]),new)
        change_volume(value=.2,sessions=[old,new])
        old.SimpleAudioVolume.SetMasterVolume.assert_not_called()

    def test_new_output_rediscovered_on_each_operation(self):
        old, new = self.session(), self.session()
        with patch("spotify_palm.volume.get_sessions", side_effect=[[old],[new]]):
            change_volume(value=.1); change_volume(value=.8)
        self.assertEqual(old.SimpleAudioVolume.value,.1)
        self.assertEqual(new.SimpleAudioVolume.value,.8)

    def test_no_nonfinite_volume(self):
        with self.assertRaises(ValueError): change_volume(value=float("nan"),sessions=[])

    def test_rejected_write_not_retried(self):
        sp = self.session()
        sp.SimpleAudioVolume.SetMasterVolume.side_effect = None
        with self.assertRaises(RuntimeError): change_volume(value=.9,sessions=[sp])
        sp.SimpleAudioVolume.SetMasterVolume.assert_called_once()


class ProtocolTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_command('{"cmd":"start","camera":2}')["camera"],2)

    def test_invalid(self):
        for line in ['[]', '{}', '{"cmd":"shell"}', '{"cmd":"volume","value":NaN}',
                     '{"cmd":"start","camera":true}', '{"cmd":"volume","value":101}', ' '*4097]:
            with self.assertRaises(ValueError): parse_command(line)

    def test_lease_expires_and_renewal(self):
        lease = Lease(0)
        self.assertFalse(lease.expired(7))
        lease.beat(7)
        self.assertFalse(lease.expired(14))
        self.assertTrue(lease.expired(16))


class CameraTests(unittest.TestCase):
    def setUp(self):
        self.cv = Mock()
        self.cap = self.cv.VideoCapture.return_value
        self.cap.isOpened.return_value = True
        self.cap.read.return_value = (True, object())
        self.hands = Mock()
        self.hands.process.return_value = NS(multi_hand_landmarks=[])
        self.factory = Mock(return_value=self.hands)
        self.cam = Camera(self.cv,self.factory)

    def test_denied_releases_camera(self):
        self.cap.isOpened.return_value = False
        with self.assertRaises(RuntimeError): self.cam.open(0)
        self.cap.release.assert_called_once()
        self.factory.assert_not_called()

    def test_missing_model_releases_camera(self):
        self.factory.side_effect = FileNotFoundError("model")
        with self.assertRaises(FileNotFoundError): self.cam.open(0)
        self.cap.release.assert_called_once()

    def test_disconnect_stops_and_releases(self):
        self.cam.open(0)
        self.cap.read.return_value = (False,None)
        with self.assertRaises(RuntimeError): self.cam.sample(0)
        self.cap.release.assert_called_once()
        self.hands.close.assert_called_once()

    def test_close_is_idempotent_and_reopen_starts_locked(self):
        self.cam.open(0)
        self.cam.gate.armed = True
        self.cam.close(); self.cam.close(); self.cam.open(0)
        self.assertFalse(self.cam.gate.armed)
        self.assertEqual(self.cap.release.call_count,1)

    def test_two_hands_never_fire(self):
        self.cam.open(0); arm(self.cam.gate)
        self.hands.process.return_value = NS(multi_hand_landmarks=[Mock(),Mock()])
        for i in range(30):
            gesture,hint,_ = self.cam.sample(1+i/10)
            self.assertIsNone(gesture)
            self.assertEqual(hint,"Usa solo una mano")


if __name__ == "__main__": unittest.main()
