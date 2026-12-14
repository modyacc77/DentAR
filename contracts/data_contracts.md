# DentAR Data Contracts & Telemetry Security Specification (v1.0)

**Owner:** Ahmed Nasr (2301044)  
**Status:** Frozen for Sprint 1 — Do not change field names or units without a team PR review.

---

## 1. Global Conventions

- **Timebase:** All timestamps (`t_ms`) are **64-bit integer Unix epoch milliseconds** synchronized to the **PC host clock**.
  - On connect, the ESP32 performs a lightweight offset sync (`PING`/`PONG` round-trip) with the Edge Gateway so `t_ms = esp_millis + offset_ms`.
- **Units (SI standard):**
  - Force: **Newtons (`N`)**
  - Position (`x, y, z`): **millimeters (`mm`)** in the **Tooth Reference Frame** (origin = center of target tooth occlusal surface; `+Z` pointing up out of the tooth).
  - Orientation / Angles: **degrees (`deg`)** (`pitch`, `yaw`, `roll`, `approach_angle_deg`) and optional 3×3 rotation matrix `R` or quaternion `[qx, qy, qz, qw]`.
  - Linear acceleration: **`m/s²`**; Angular velocity: **`deg/s`**; Tool-tip speed: **`mm/s`**.
- **Honesty / Invalid Data Rule:** If a sensor disconnects, a marker is occluded beyond the IMU fallback window, or `valid == false`, downstream scoring **MUST** mark the affected metric as `"unassessable"` rather than guessing or interpolating fake scores.

---

## 2. Stream Schemas

### 2.1 `sensor` Stream — ESP32 / Simulator → Backend Edge Gateway
- **Transport:** WebSocket (`ws://<host>:8000/ws/sensor`) — upgradeable to `wss://` on LAN.
- **Target Rate:** `100 Hz` (every `10 ms`).

```json
{
  "type": "sensor",
  "device_id": "esp32-station-01",
  "session_id": "sess_20261214_001",
  "seq": 1042,
  "t_ms": 1797207600120,
  "force_n": 1.85,
  "overload": false,
  "imu": {
    "ax": 0.12,
    "ay": -0.04,
    "az": 9.79,
    "gx": 1.4,
    "gy": -0.8,
    "gz": 0.3
  },
  "valid": true
}
```

### 2.2 `pose` Stream — Fixed Overhead Camera CV (Alaa) → Sensor Fusion / Backend
- **Transport:** WebSocket (`ws://<host>:8000/ws/pose`).
- **Target Rate:** `30 fps` (every `~33 ms`).

```json
{
  "type": "pose",
  "camera_id": "cam-overhead-01",
  "session_id": "sess_20261214_001",
  "frame_id": 312,
  "t_ms": 1797207600133,
  "tool_tip_mm": { "x": 1.4, "y": -0.6, "z": 0.8 },
  "quat": [0.01, -0.08, 0.02, 0.996],
  "markers_visible": [10, 11],
  "confidence": 0.94,
  "valid": true
}
```
> When markers are occluded, send `"valid": false`, `"confidence": 0.0`, and `"markers_visible": []`.

### 2.3 `state` Stream — Backend (Fused + Scored) → Unity AR App (Adham & Mariam)
- **Transport:** WebSocket (`ws://<host>:8000/ws/state/{session_id}`).
- **Target Rate:** `30 Hz`.

```json
{
  "type": "state",
  "session_id": "sess_20261214_001",
  "t_ms": 1797207600150,
  "tracking_status": "ok",
  "tool_tip_mm": { "x": 1.4, "y": -0.6, "z": 0.8 },
  "angles_deg": { "pitch": 11.2, "yaw": -2.4, "roll": 0.9, "approach_deviation": 11.5 },
  "force_n": 2.1,
  "speed_mm_s": 4.8,
  "zone": "yellow",
  "in_target_boundary": true,
  "provisional_score": 84.0,
  "alerts": [
    { "code": "FORCE_HIGH", "severity": "warning", "message": "Reduce force" }
  ]
}
```
- `tracking_status`: `"ok"` | `"imu_fallback"` | `"lost"`
- `zone`: `"green"` (safe) | `"yellow"` (warning) | `"red"` (critical)

### 2.4 `session` Summary — Backend REST API → Dashboard
- **Endpoint:** `GET /api/v1/sessions/{session_id}`

```json
{
  "session_id": "sess_20261214_001",
  "student_id": "2301044",
  "procedure": "class_1_molar_prep",
  "started_at_ms": 1797207500000,
  "ended_at_ms": 1797207680000,
  "scoring_engine": "rule_v1",
  "overall_score": 84.5,
  "metrics": {
    "peak_force_n": 3.2,
    "mean_force_n": 1.4,
    "time_over_force_limit_s": 4.1,
    "mean_angle_deviation_deg": 9.8,
    "mean_speed_mm_s": 5.2,
    "out_of_boundary_count": 2,
    "unassessable_ratio": 0.03
  },
  "errors": [
    { "t_ms": 1797207542000, "code": "FORCE_HIGH", "value": 3.2, "limit": 2.5 },
    { "t_ms": 1797207611000, "code": "OUT_OF_BOUNDARY", "deviation_mm": 1.3 }
  ]
}
```

---

## 3. Security Controls (ESP32 ↔ Backend ↔ Clients)

1. **Device Authentication (ESP32 / Simulator → Edge Gateway):**
   - Each hardware station has a provisioned `device_id` and pre-shared key (`DENTAR_DEVICE_SECRET`, stored in `.env` on PC and NVS flash on ESP32 — never committed to Git).
   - Handshake uses header `X-Device-Id` + `X-Timestamp` + `X-Signature` (`HMAC-SHA256(secret, device_id + ":" + timestamp)`), with a ±30s replay window.
2. **User Authentication (Dashboard & AR Client → Backend):**
   - Role-based JWT authentication (`student`, `instructor`, `admin`).
   - Students can only read their own sessions; instructors can view assigned students and rubric configs.
3. **Input Validation & Safety:**
   - Strict Pydantic schema validation on every WebSocket message and REST payload.
   - Reject out-of-range values (e.g., `force_n < 0` or `force_n > 50`, `NaN`/`Infinity`) and rate-limit malformed packets.
4. **Transport:** Local isolated lab Wi-Fi/VLAN; enable TLS (`wss://` / `https://`) with a local CA cert for production/demo hardening.
