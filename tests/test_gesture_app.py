"""Tests for the volume gestures that need no webcam, display or real key presses."""
import sys
import types
from pathlib import Path

import pytest

# Stand-in for pyautogui: records key presses instead of sending them (and needs no display).
pressed = []
sys.modules["pyautogui"] = types.SimpleNamespace(press=pressed.append)
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hand_gesture"))
import gesture_app as g  # noqa: E402


@pytest.fixture(autouse=True)
def reset():
    pressed.clear()
    g.last_action, g.last_press_time, g.muted = None, 0.0, False


def points(thumb, index=0, middle=0, ring=0, pinky=0):
    """21 (x, y) landmark points with the given fingers raised."""
    lm = [(50, 50)] * 21
    lm[3], lm[4] = (50, 50), ((60, 50) if thumb else (40, 50))
    for raised, tip in zip((index, middle, ring, pinky), (8, 12, 16, 20)):
        lm[tip - 2] = (50, 50)
        lm[tip] = (50, 30) if raised else (50, 70)
    return lm


@pytest.mark.parametrize("lm, action", [
    (points(0), "volumedown"),
    (points(1, 1, 1, 1, 1), "volumeup"),
    (points(1), "volumemute"),
    (points(0, 1, 1), None),
])
def test_poses_map_to_keys(lm, action):
    assert g.action_for(g.fingers_up(lm)) == action


def hold(action, seconds, fps=30, start=100.0):
    for frame in range(int(seconds * fps)):
        g.apply_action(action, now=start + frame / fps)


def test_holding_thumbs_up_toggles_mute_once():
    hold("volumemute", 2)
    assert pressed == ["volumemute"] and g.muted is True


def test_thumbs_up_again_after_lowering_the_hand_toggles_back():
    hold("volumemute", 1, start=0)
    hold(None, 0.5, start=1)
    hold("volumemute", 1, start=2)
    assert pressed == ["volumemute", "volumemute"] and g.muted is False


def test_holding_a_volume_gesture_repeats_at_a_steady_rate():
    hold("volumeup", 1)                      # 30 frames
    assert pressed.count("volumeup") == 5    # once every 0.2 s, not once per frame


def test_switching_gestures_acts_immediately():
    hold("volumeup", 0.1, start=0)
    hold("volumedown", 0.1, start=0.1)
    assert pressed == ["volumeup", "volumedown"]


class Camera:
    def __init__(self, opened):
        self.opened, self.released = opened, False
    def isOpened(self):
        return self.opened and not self.released
    def read(self):
        return False, None
    def release(self):
        self.released = True


@pytest.mark.parametrize("opened", [False, True])
def test_missing_or_lost_camera_ends_the_stream_with_a_message(monkeypatch, opened):
    monkeypatch.setattr(g, "cap", None)
    monkeypatch.setattr(g.cv2, "VideoCapture", lambda index: Camera(opened))
    assert list(g.generate_frames()) == []
    assert g.gesture == "Camera not available"
    assert g.cap is None or not g.cap.isOpened()   # it will be reopened next time


def test_routes_work():
    client = g.app.test_client()
    assert client.get("/").status_code == 200
    assert "gesture" in client.get("/gesture").get_json()
