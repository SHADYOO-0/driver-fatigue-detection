<div align="center">

# 🚗 Driver Fatigue Detection

**Real-time driver drowsiness and fatigue monitoring using OpenCV, MediaPipe Face Landmarker, EAR, MAR, and PERCLOS.**

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Face%20Landmarker-0097A7?style=for-the-badge&logo=google&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Geometry-013243?style=for-the-badge&logo=numpy&logoColor=white)

</div>

---

## 📖 Overview

This project detects signs of driver fatigue in real time from a live webcam feed. Using **MediaPipe's `FaceLandmarker`** model (`face_landmarker.task`), it tracks facial landmarks frame by frame to measure:

- **Eye Aspect Ratio (EAR)** — detects eye closure and tracks prolonged eye-closure duration.
- **Mouth Aspect Ratio (MAR)** — detects mouth opening and tracks yawning duration.
- **PERCLOS** — computes the percentage of time eyes remain closed over a rolling **60-second** window.

These indicators are combined by a rule-based decision engine (`decision.py`) to classify the driver's live state and display metrics directly on the video feed.

---

## ✨ Features

- **Real-Time Facial Landmark Tracking** — Extracts 2D pixel landmarks for the full face, eyes, and mouth using MediaPipe `RunningMode.VIDEO` (`num_faces=1`).
- **Multi-Signal Fatigue Analysis** — Combines instantaneous eye closure (`EAR`), sustained yawning (`MAR`), and rolling fatigue (`PERCLOS`) rather than relying on a single metric.
- **Live Color-Coded HUD** — Overlays landmark points (green face mesh, blue eyes, red mouth), numerical readouts, timers, and the overall state onto the webcam window.
- **Modular Structure** — Separates geometric math (`calculear.py`), classification rules (`decision.py`), and the capture/UI loop (`detectionVisage.py`), plus standalone diagnostic scripts for quick testing.

---

## 🧠 How It Works

### Processing Pipeline

```mermaid
flowchart LR
    A["Webcam Frame<br/>(cv2.VideoCapture)"] --> B["RGB Conversion<br/>&amp; mp.Image"]
    B --> C["MediaPipe<br/>FaceLandmarker"]
    C -->|Face Detected| D["Compute EAR<br/>(Left &amp; Right Eyes)"]
    C -->|Face Detected| E["Compute MAR<br/>(Mouth Landmarks)"]
    C -->|No Face| F["State:<br/>visage non detecte"]
    D --> G["Track Closure Duration<br/>&amp; 60s PERCLOS Window"]
    E --> H["Track Mouth-Open<br/>Duration"]
    G --> I["determiner_etat()<br/>(decision.py)"]
    H --> I
    I --> J["Live HUD Overlay<br/>(OpenCV Window)"]
    F --> J
```

### Tracked Metrics

| Metric | Landmarks Used (MediaPipe Indices) | Formula / Logic |
| :--- | :--- | :--- |
| **EAR** *(Eye Aspect Ratio)* | Right eye: `[33, 160, 158, 133, 153, 144]`<br/>Left eye: `[362, 385, 387, 263, 373, 380]` | $\text{EAR} = \dfrac{\lVert p_2 - p_6 \rVert + \lVert p_3 - p_5 \rVert}{2 \cdot \lVert p_1 - p_4 \rVert}$ averaged across both eyes |
| **MAR** *(Mouth Aspect Ratio)* | Mouth: `[61, 291, 13, 14]`<br/>*(corners: 61, 291; inner lips: 13, 14)* | $\text{MAR} = \dfrac{\lVert p_{13} - p_{14} \rVert}{\lVert p_{61} - p_{291} \rVert}$ |
| **PERCLOS** *(60s Sliding Window)* | Rolling `deque` of `(timestamp, is_closed)` | $\text{PERCLOS} = \dfrac{\text{closed frames in last 60s}}{\text{total frames in last 60s}} \times 100$ |

---

## 🚦 Fatigue Classification & Thresholds

### Active Indicators (`decision.py`)

| Indicator | Condition |
| :--- | :--- |
| **Prolonged Eye Closure** (`fermeture_prolongee`) | `ear < 0.20` continuously for `>= 1.5 s` |
| **High PERCLOS** (`perclos_eleve`) | `perclos >= 20.0 %` over the 60-second window |
| **Yawning** (`baillement`) | `mar > 0.60` continuously for `>= 1.5 s` |

### Output States

| Displayed State | Trigger Rule | HUD Color |
| :--- | :--- | :---: |
| **`normal`** | None of the three indicators are active | 🟢 Green |
| **`vigilance reduite`** | Any **1** indicator is active (`fermeture_prolongee`, `perclos_eleve`, or `baillement`) | 🟠 Orange |
| **`fatigue suspectee`** | **2 or more** indicators active (`perclos_eleve` + `baillement`, or `fermeture_prolongee` + either of the other two) | 🔴 Red |
| **`visage non detecte`** | No face landmarks detected in the current frame | ⚪ White |

---

## 📁 Project Structure

```text
.
├── detectionVisage.py       # Main real-time webcam detection & HUD application
├── calculear.py             # Euclidean distance & Eye Aspect Ratio (EAR) calculation
├── decision.py              # Fatigue state classification rules & thresholds
├── face_landmarker.task     # Pre-trained MediaPipe Face Landmarker model asset
├── testcam.py               # Standalone webcam feed check
├── testmediapipe.py         # Verifies MediaPipe & FaceLandmarker API availability
└── testear.py               # Quick sanity test for calculer_ear()
```

---

## 🚀 Getting Started

### 1. Prerequisites

- **Python 3.x**
- A working **webcam**
- Note: `detectionVisage.py` and `testcam.py` open the camera using `cv2.CAP_DSHOW` (Windows DirectShow backend). On macOS or Linux, change `cv2.VideoCapture(0, cv2.CAP_DSHOW)` to `cv2.VideoCapture(0)`.

### 2. Install Dependencies

```bash
pip install opencv-python mediapipe numpy
```

### 3. Verify Your Setup (Optional)

Run the included diagnostic scripts to verify each component before launching the main application:

```bash
# Check MediaPipe and FaceLandmarker availability
python testmediapipe.py

# Check EAR calculation on sample coordinates
python testear.py

# Check webcam capture (press 'q' to quit)
python testcam.py
```

### 4. Run the Fatigue Detector

Make sure you run the script from the project directory so it can locate `face_landmarker.task`:

```bash
python detectionVisage.py
```

- A window titled **`detection de fatigue`** will open showing your camera feed and live metrics (`ear`, `mar`, `fermeture`, `baillement`, `perclos`, and `etat`).
- Press **`q`** at any time to stop the camera and close the window.

---

## ⚙️ Configuration & Tuning

Threshold constants are defined at the top of **`detectionVisage.py`** (for timers and PERCLOS tracking) and **`decision.py`** (for state classification). If you adjust them, keep both files in sync:

| Constant | Default | Purpose |
| :--- | :--- | :--- |
| `SEUIL_EAR` | `0.20` | EAR threshold below which eyes are considered closed |
| `SEUIL_MAR` | `0.60` | MAR threshold above which the mouth is considered open (yawning) |
| `SEUIL_PERCLOS` | `20.0` | PERCLOS percentage (`decision.py`) considered high fatigue |
| `DUREE_FERMETURE` | `1.5` | Seconds of continuous eye closure to trigger `fermeture_prolongee` |
| `DUREE_BAILLEMENT` | `1.5` | Seconds of continuous open mouth to trigger `baillement` |
| `FENETRE_PERCLOS` | `60.0` | Rolling window duration in seconds (`detectionVisage.py`) |
