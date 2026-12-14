# Fixed-Camera Computer Vision Tracking

**Owner:** Alaa Ahmed (2301054)

## Scope
- Calibrate the fixed overhead 1080p/30fps camera using OpenCV (intrinsic matrix + lens distortion).
- Design and print ArUco fiducial markers for the typodont (reference frame) and handpiece.
- Track markers in real time and emit `pose` JSON messages (`tool_tip_mm`, quaternion, `confidence`, `valid`) matching `contracts/data_contracts.md`.

## Sprint 1 (Zero Hardware)
Print two small ArUco markers, tape one to a pen and one to a fixed box, and run OpenCV tracking on a laptop webcam.
