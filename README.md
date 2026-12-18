# Hand Gesture Volume Control

Control your **system volume** using **hand gestures** through your **webcam** — no keyboard or mouse required!
This project uses **Python**, **MediaPipe**, **Flask**, and **PyAutoGUI** to recognize gestures in real time and trigger volume control actions.

---

## Features

* **Open Hand → Increases volume**
* **Fist → Decreases volume**
* **Thumb Up → Mutes/Unmutes**
* Live webcam feed directly in browser
* Works on all laptops and Windows PCs (no driver issues)
* Real-time gesture recognition with smooth detection

---

## Technologies Used

| Component     | Purpose                                        |
| ------------- | ---------------------------------------------- |
| **Python**    | Main programming language                      |
| **OpenCV**    | Access and process webcam video feed           |
| **MediaPipe** | Detect hand landmarks and gestures             |
| **Flask**     | Create a local web interface for visualization |
| **PyAutoGUI** | Simulate real system volume key presses        |

---

## Installation & Setup

### 1. Clone or Download the Repository

```bash
git clone https://github.com/Pranava-M/Hand-Gesture-Volume-Control.git
cd Hand-Gesture-Volume-Control
```

### 2. Install Required Packages

Requires **Python 3.9–3.12**. Inside a virtual environment, run:

```bash
pip install -r requirements.txt
```

MediaPipe is pinned to 0.10.21 because version 0.10.30 removed the `mp.solutions` API this project uses; a plain `pip install mediapipe` installs a version that crashes on start.

### 3. Folder Structure

```
Hand-Gesture-Volume-Control/
├── requirements.txt
└── hand_gesture/
    ├── gesture_app.py
    └── templates/
        └── index.html
```

> ⚠️ Make sure the `index.html` file is inside a folder named `templates` (Flask requires this).

---

## ▶ How to Run

1. Run the Python file:

   ```bash
   cd hand_gesture
   python gesture_app.py
   ```

2. Open your browser and go to:

   ```
   http://127.0.0.1:5000/
   ```

3. Allow camera access when prompted.

4. Show your hand gestures in front of the camera to control your volume!

---

## How It Works

1. **Camera Feed**
   The webcam captures live video frames using OpenCV.

2. **Hand Detection (MediaPipe)**
   MediaPipe detects 21 hand landmarks in each frame — tips, joints, and wrist points.

3. **Gesture Recognition**
   Using landmark positions:

   * The program checks if each finger is raised or folded.
   * The number and pattern of raised fingers determine which gesture is shown.

4. **Action Trigger (PyAutoGUI)**
   Each gesture sends a simulated keyboard command:

   * `volumeup` → Increase volume
   * `volumedown` → Decrease volume
   * `volumemute` → Toggle mute/unmute

   Holding an open hand or a fist repeats the key five times a second, so the volume changes at a steady,
   controllable rate. A thumbs-up toggles mute once; lower your hand and raise it again to toggle back.

5. **Web Display (Flask)**
   Flask hosts a simple webpage that:

   * Shows the live camera feed.
   * Displays the detected gesture text dynamically.

---

## Best Hand Gestures

| Gesture               | Action                              | Description                       |
| --------------------- | ----------------------------------- | --------------------------------- |
| **Open Hand**     | Volume Up                           | Raise all five fingers clearly    |
| **Fist**           | Volume Down                         | Fold all fingers into a fist      |
| **Thumb Up**       | Mute / Unmute                       | Raise only your thumb             |
| **Two Fingers**    | Detected as "2 Fingers" (no action) | Used just for testing recognition |
| **Other gestures** | Detected count only                 | No volume change triggered        |

> 💡 Ensure your hand is **fully visible** and **well-lit** for accurate detection.

---

## Troubleshooting

| Problem               | Possible Fix                                                          |
| --------------------- | --------------------------------------------------------------------- |
| “No Hand Detected”  | Move your hand closer or adjust lighting                              |
| “Camera not available” | Close other apps using the webcam, then reload the page             |
| Volume not changing | Run Python as administrator (required for key events on some systems) |
| Laggy video         | Lower resolution or close background processes                        |

---

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

The tests need no webcam and send no real key presses: they check how hand poses map to keys, that a held
thumbs-up toggles mute only once, the volume repeat rate, and that a missing camera is reported. CI runs them on
every pull request.

---

## Example Output

**Web Interface Preview:**

```
✋ Hand Gesture Volume Control
Show your hand to the camera!

Detected Gesture: 🖐️ Open Hand (Volume Up)
```

---

## Future Enhancements

* Control media playback (play/pause/next)
* Add AI-based gesture training for custom actions
* Show real-time on-screen volume bar
* Add mobile compatibility for gesture streaming

---

### Author

**Pranav Machireddy** — B.Tech Computer Science and Engineering, Amrita Vishwa Vidyapeetham  
[Portfolio](https://pranav-machireddy.netlify.app) · [LinkedIn](https://www.linkedin.com/in/pranav-machireddy-554163311) · [GitHub](https://github.com/Pranava-M)
