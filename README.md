# AERO-TITAN: Virtual Drone Simulator

A real-time 3D drone simulator controlled entirely by your hand — no controller needed. Uses **MediaPipe** to track your hand through a webcam and maps hand position and span to drone movement in a procedurally generated 3D world built with the **Ursina engine**.

---

## Demo

Control the drone by holding your hand up to your webcam:

- **Move your hand left/right** → drone steers left/right
- **Move your hand up/down** → drone gains/loses altitude
- **Spread your fingers wider** → drone accelerates
- **Close your hand** → drone slows down

Press `Q` in the webcam window to quit.

---

## Features

- **Hand tracking control** — MediaPipe Hands detects a single hand in real time; wrist position controls direction, finger spread controls throttle
- **Smoothed input** — rolling average buffers (size 5–7) on X, Y, and speed to eliminate jitter
- **Procedural world generation** — city-block buildings spawn ahead of the drone and despawn behind it, keeping the scene infinite without memory buildup
- **Engine particle system** — cyan exhaust particles trail the drone at high speed, scaling and fading over time
- **3D rotor animation** — four spinning rotor blades with speed-proportional RPM
- **Atmospheric rendering** — directional sunlight with shadows, ambient fill light, dark fog, water plane, and wide ground planes flanking a river corridor
- **Third-person chase camera** — camera is parented to the drone and follows smoothly

---

## Tech Stack

| Component | Library |
|---|---|
| 3D Engine | [Ursina](https://www.ursinaengine.org/) |
| Hand Tracking | [MediaPipe](https://mediapipe.dev/) |
| Camera / Video | OpenCV (`cv2`) |
| Language | Python 3 |

---

## Installation

### Prerequisites

- Python 3.9+
- A webcam

### Install dependencies

```bash
pip install ursina mediapipe opencv-python
```

### Run

```bash
python dronesim.py
```

Two windows will open — the **Ursina 3D viewport** and the **webcam feed** with hand landmark overlay. Hold your hand up in frame to start flying.

---

## Controls

| Gesture | Action |
|---|---|
| Hand position (left/right) | Steer drone horizontally |
| Hand position (up/down) | Control altitude |
| Fingers spread wide | Increase speed / throttle |
| Fingers close together | Decrease speed |
| Press `Q` in webcam window | Quit |

---

## Project Structure

```
virtual-drone-simulator/
└── dronesim.py      # Full simulator — engine, hand tracking, world, drone, particles
```

---

## How It Works

```
Webcam frame
    │
    ▼
MediaPipe Hands  →  Landmark coordinates (21 points)
    │
    ├── Wrist (lm[0]) x,y  →  Drone steering target (X, Y)
    └── Thumb-to-pinky distance (lm[4] to lm[20])  →  Throttle / speed
    │
    ▼
Smoothing buffers (deque, maxlen 5–7)
    │
    ▼
Drone velocity update  →  position += velocity * dt
    │
    ▼
Ursina renders frame  +  WorldManager spawns/destroys building chunks
```

---

## Requirements

```
ursina
mediapipe
opencv-python
```

---

## Known Limitations

- Requires good lighting for reliable hand detection
- Single hand only (MediaPipe configured with `max_num_hands=1`)
- No collision detection with buildings (fly-through)
- Webcam feed window must stay focused for `Q` quit to register

---

## Author

**Pronit Das**
B.Tech/M.Tech Integrated CSE (Cybersecurity) · National Forensic Sciences University, Dharwad
[github.com/pronitdxd](https://github.com/pronitdxd)
