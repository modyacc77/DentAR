# Kinematics & Sensor Fusion

**Owner:** Lamees Mamdouh (2301176)

## Scope
- Compute coordinate transforms (`camera frame → tooth frame → AR space`).
- Calculate handpiece orientation (`pitch`, `yaw`, `roll`, `approach_deviation`) and tool-tip speed (`mm/s`).
- Fuse fixed-camera `pose` (30 fps) with ESP32 `imu` (100 Hz) via a Kalman or complementary filter.
- Handle short marker occlusion (`tracking_status: "imu_fallback"`) and flag prolonged loss (`"lost"`) so scoring marks metrics unassessable.

## Sprint 1 (Zero Hardware)
Build and plot the filter using packets from `../simulator/mock_esp32.py` and Alaa's pen-tracking `pose` stream.
