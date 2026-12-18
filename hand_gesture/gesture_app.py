# gesture_app.py
import time

from flask import Flask, render_template, Response, jsonify
import cv2
import mediapipe as mp
import pyautogui

app = Flask(__name__)

# ---- Mediapipe setup ----
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)
cap = None  # opened when the video stream starts

gesture = "No Hand Detected"
muted = False

# Frames arrive about 30 times a second. Mute toggles once per thumbs-up, and holding a volume
# gesture repeats the key at a steady rate instead of on every frame.
VOLUME_REPEAT_SECONDS = 0.2
last_action = None
last_press_time = 0.0


def fingers_up(lm, tip_ids=(4, 8, 12, 16, 20)):
    """Which fingers are raised (thumb, index, middle, ring, pinky), from landmark (x, y) points."""
    fingers = [1 if lm[tip_ids[0]][0] > lm[tip_ids[0] - 1][0] else 0]
    for i in range(1, 5):
        fingers.append(1 if lm[tip_ids[i]][1] < lm[tip_ids[i] - 2][1] else 0)
    return fingers


def action_for(fingers):
    """The key a hand pose maps to, or None."""
    if sum(fingers) == 0:
        return "volumedown"
    if sum(fingers) == 5:
        return "volumeup"
    if fingers == [1, 0, 0, 0, 0]:
        return "volumemute"
    return None


def apply_action(action, now=None):
    """Press the key for this frame's pose, if it is time to."""
    global last_action, last_press_time, muted
    now = time.monotonic() if now is None else now
    if action is None:
        last_action = None
        return
    if action == "volumemute":
        should_press = last_action != "volumemute"          # once per gesture
    else:
        should_press = action != last_action or now - last_press_time >= VOLUME_REPEAT_SECONDS
    if should_press:
        pyautogui.press(action)
        last_press_time = now
        if action == "volumemute":
            muted = not muted
    last_action = action


LABELS = {
    "volumedown": "👊 Fist (Volume Down)",
    "volumeup": "🖐️ Open Hand (Volume Up)",
    "volumemute": "👍 Thumb Up (Mute/Unmute)",
}


def detect_gesture(frame):
    global gesture, muted

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            h, w, _ = frame.shape
            lm = [(int(l.x * w), int(l.y * h)) for l in hand_landmarks.landmark]
            fingers = fingers_up(lm)
            action = action_for(fingers)
            apply_action(action)
            gesture = LABELS.get(action, f"{sum(fingers)} Fingers")
    else:
        gesture = "No Hand Detected"
        apply_action(None)

    return frame


def get_camera():
    """Open the webcam on first use, and again if it was lost."""
    global cap
    if cap is None or not cap.isOpened():
        cap = cv2.VideoCapture(0)
    return cap


def generate_frames():
    global gesture, cap
    camera = get_camera()
    if not camera.isOpened():
        gesture = "Camera not available"
        print("Could not open the webcam. Check that it is connected and not used by another app.")
        return
    while True:
        success, frame = camera.read()
        if not success:
            gesture = "Camera not available"
            camera.release()
            cap = None
            break
        frame = detect_gesture(frame)
        ret, buffer = cv2.imencode('.jpg', frame)
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/gesture')
def get_gesture():
    return jsonify({'gesture': gesture})


if __name__ == "__main__":
    # No debug mode: its auto-reloader runs this file twice, and both copies tried to open the webcam.
    app.run(debug=False)
