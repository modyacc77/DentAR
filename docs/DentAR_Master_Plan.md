# DentAR — Master Plan (Single Source of Truth)

**Title:** AI-Powered Physical Dental Training and Skill Assessment System with Smart-Glasses Feedback (Working name: DentAR)
**Supervisors:** Dr. Ahmed Shehata | Eng. Ahmed Elsayed
**Team:** 8 students. Course: Graduation Project 1 (CCS460), Form RST-GP-02, 2026–2027, Al-Ryada University for Science and Technology (RST)

> Every form, report and presentation must be copied from this file, not written from scratch. Any change goes here first.

---

## 1. Project definition

**Problem:** Pre-clinical dental training uses a physical typodont, and the instructor grades it by observation. That grading is slow and subjective. Virtual simulators give feedback but lack real physical contact.

**Solution:** A low-cost intelligent physical training system: a real dental typodont jaw with replaceable artificial teeth + an instrumented handpiece (IMU + ArUco markers) + a load-cell force sensor under the target tooth + a fixed overhead tracking camera + an ESP32 acquisition unit + an AI skill assessment engine + AR smart glasses (XREAL Air 2 Ultra) that show live feedback (force, angle, speed, target-area ring, error alerts, score) directly in the student's field of view without looking away from the working area.

**Scope of the first prototype:** ONE specialist-approved pre-clinical procedure, e.g. a Class I cavity / tooth preparation on one molar. The exact procedure, target outline, and rubric thresholds are finalized with the dental specialist in weeks 1–2.

**Out of scope:** clinical use on real patients, motorized haptic force-feedback arms, multi-procedure support in v1, claiming clinical validity from a small initial dataset, and raw camera-stream extraction from the smart glasses (restricted by the XREAL SDK).

## 2. Key decision: what "AR" means here

| | Option | Decision |
|---|---|---|
| **Target (final)** | **AR glasses.** The student sees the real typodont directly and Unity draws the target zone, tool-tip and warnings in the glasses display. | **This is the product.** |
| Dev & fallback | **Monitor/tablet AR.** A fixed camera feeds a screen with the same Unity overlay. | Used while developing and as the demo fallback if the glasses fail. |
| Rejected | Opaque VR. The student cannot see the real tooth. | Rejected. It contradicts the physical-practice idea. |

**Update:** the team decided to use AR glasses. The Unity app is built once and runs on the monitor first, then on the glasses.

**Glasses selection criteria (decide in week 1–2, before buying):**
1. A Unity SDK that is actively maintained, with a working sample project.
2. 6DoF head tracking or a camera we can use, so the overlay stays anchored to the typodont when the head moves.
3. Price and availability in Egypt, and a PC/phone connection that supports our Wi-Fi stream.
4. If the glasses have no usable camera, the anchor comes from an ArUco marker on the typodont seen by our fixed camera, plus a one-time glasses-to-camera calibration (harder, so prefer glasses with their own tracking).

Shortlist to compare (verify the current SDK status before buying): XREAL Air 2 Ultra, Rokid Max/Station, Viture. A passthrough headset such as Quest 3 is the safe backup because it has the best developer support.

**Question for the doctor (yes/no):** "Is an AR glasses display with a monitor fallback acceptable instead of a VR headset?"

### 2.1 Chosen glasses: XREAL Air 2 Ultra

**Confirmed (XREAL official/developer sources, verify again before buying):**
- 6DoF tracking and hand tracking, from the built-in sensors.
- Unity supported through the XREAL SDK (3.0+), with AR Foundation / XRI support. No native OpenXR.
- Needs a **host device** to run the app: XREAL Beam Pro or a compatible Android phone, connected by USB-C. The app does **not** run on the PC.
- Raw camera/sensor data is restricted. Developers get processed outputs only (head pose, hand tracking, depth mesh).
- Launch price about \$699 for the glasses alone. The host device is an extra cost.

**What this changes in the design:**
1. The Unity app is an **Android build** running on the host. It receives the `state` stream from the backend over Wi-Fi (WebSocket) and draws the overlay.
2. We **cannot use the glasses' camera for ArUco tracking.** Handpiece tracking stays with our **fixed camera** on the PC (Alaa's module). The glasses only display.
3. **Anchoring:** the typodont is fixed on the table. At the start of each session the student runs a short **alignment step** (hand tracking or aligning a ghost model to the real base). After that the glasses' 6DoF tracking keeps the overlay locked to the typodont. The fixed camera sees the typodont marker, so both systems use the same **tooth frame**. Re-align if the typodont is moved.
4. Everything is developed first on the monitor version, then built for the glasses.

**Purchase list (to confirm in week 1–2, prices TBD):**
- **Required for MVP:** XREAL Air 2 Ultra AR glasses + a compatible Android host (XREAL Beam Pro or a phone from XREAL's supported list) + fixed overhead 1080p/30fps USB tracking camera with mount/arm + dental typodont jaw with replaceable teeth + dental handpiece + load cell & HX711 amplifier + IMU (MPU6050/9250) + ESP32 dev board + ArUco marker tags + laptop/workstation (AI, backend, dashboard).
- **Optional (later):** dedicated instructor monitor (for classroom demos; laptop screen covers development/fallback), optional handpiece vibration alert.

**Backup plan if the glasses or host are delayed or fail:** monitor AR demo (same Unity project), or a Quest 3 passthrough.

## 3. System architecture & key functions

**Key Functions (7):**
1. **Real-Time Sensor Monitoring:** Collect force, orientation (angle), and motion data from the typodont load cell and handpiece IMU via ESP32.
2. **Camera-Based Instrument Tracking:** Track ArUco markers on the handpiece and typodont using a fixed overhead camera (required for MVP because the XREAL SDK restricts raw glasses-camera access) to estimate tool-tip position and trajectory in the tooth frame.
3. **Sensor Fusion & Signal Processing:** Filter noise, synchronize timestamps, and fuse fixed-camera pose with IMU orientation/motion (handling brief marker occlusion and IMU drift).
4. **AI-Based Skill Assessment:** Evaluate performance against specialist-approved reference patterns and rubrics (v1 transparent rule-based baseline; v2 ML error classifier trained on recorded expert/novice data) to score force, angle, speed, trajectory, and target accuracy.
5. **Smart-Glasses Real-Time Feedback:** Render live AR guidance (target-area ring, force/angle/speed indicators, error alerts, provisional score) in the student's field of view on XREAL Air 2 Ultra (with monitor AR as dev/fallback).
6. **3D Digital Visualization (Digital Twin):** Display a 3D tooth model (enamel, dentin, pulp layers) showing target region, instrument trajectory, and estimated preparation progress/heatmap.
7. **Performance Feedback & Progress Tracking:** Store session metrics, error logs, and scores in a database and display student/instructor dashboards with historical progress reports.

**System Modules (5):**
- **M1 — Input & Sensing:** Load cell/force sensor under the typodont, IMU on the handpiece, fixed overhead tracking camera + ArUco markers (MVP required).
- **M2 — Preprocessing & Edge Processing:** ESP32 acquisition, timestamping, signal filtering, time synchronization, sensor fusion, and kinematic feature extraction.
- **M3 — Intelligent Decision Engine:** Skill assessment, error detection, expert-reference comparison, rule-based + ML scoring, and adaptive difficulty investigation.
- **M4 — Smart Glasses & Real-Time Feedback:** XREAL Air 2 Ultra AR display (via Android host + XREAL SDK 3.0+ 6DoF anchoring), live HUD & warnings, monitor AR dev/fallback, and optional vibration alert.
- **M5 — Connectivity & User Interface:** Secure Wi-Fi/WebSocket telemetry, FastAPI backend, 3D digital twin, student/instructor web dashboard, reports, and session-history database.

```
Typodont + Handpiece
  ├─ Load cell (HX711) ─┐
  ├─ IMU (MPU6050/9250) ┴─► ESP32 ──Wi-Fi WebSocket──┐
  └─ ArUco markers ──► Fixed Camera ──► CV (Python) ─┤
                                                     ▼
                                        Backend (FastAPI) + DB
                                 sync · fusion · features · scoring
                                                     │
                   ┌─────────────────┬───────────────┼─────────────────┐
                   ▼                 ▼               ▼                 ▼
       XREAL Air 2 Ultra       AI/Scoring      Web Dashboard      Session DB
       (via Android Host,      Engine          (history, reports, (PostgreSQL /
       Unity AR + 3D Twin)                     3D twin view)       SQLite dev)
```

**Tech stack (fixed):** ESP32 (Arduino/PlatformIO), Python 3.11 (OpenCV, NumPy, scikit-learn / PyTorch), FastAPI + WebSocket, PostgreSQL (SQLite in dev), Unity (C#) + XREAL SDK 3.0+, web dashboard (React or Unity UI).

## 4. Data contracts (owned by the Architecture owner)

All timestamps are in **PC clock milliseconds**. The ESP32 syncs its offset on connect.

| Stream | From → To | Rate | Fields |
|---|---|---|---|
| `sensor` | ESP32 → Backend | 100 Hz | `seq, t_ms, force_n, ax, ay, az, gx, gy, gz` |
| `pose` | Tracking → Backend | 30 fps | `t_ms, tool_tip_xyz (tooth frame), R (3×3), confidence, valid` |
| `state` | Backend → AR app | 30 Hz | fused pose, force, angle, speed, zone (green/yellow/red), warnings |
| `session` | Backend → Dashboard | per session | metrics, score, error labels, trajectory, timestamps |

Rule: if `valid=false` or the data is missing, the metric is marked **unassessable**. We never guess a score.

## 5. Metrics and scoring

Measured per session: peak force, mean force, time over the force limit, approach angle deviation, speed profile, path deviation from the target outline, out-of-boundary contacts, and time on task.

Scoring is **two-stage and honest**:
1. **v1 (rule-based):** thresholds and weights approved by the dental specialist. This is the baseline and it ships.
2. **v2 (ML):** a classifier for error types, trained on data we record ourselves (expert + novice runs). We report its limits (small dataset) and we do not claim clinical validity.

## 6. Work division (8 people, one clear owner per module)

| # | Student | Module | Main deliverables |
|---|---|---|---|
| 1 | **Ahmed Nasr** (2301044) | **Hardware, Firmware, Channel Security & Data Contracts** | Pick and wire the load cell + HX711 and the IMU. Build the typodont base with force sensor mounting and the handpiece mount for the IMU and markers. ESP32 firmware (sampling, timestamps, WebSocket). Calibration and overload protection. Owns the data contracts (week 1–2) and secures the ESP32↔PC telemetry channel. |
| 2 | **Anas Ehab** (2301064) | **Backend, Edge Gateway & System Integration** | PC-side Edge Gateway (receives ESP32 stream, time sync, data validation), FastAPI backend, session management, DB schema and storage, REST/WebSocket APIs for the AR app and dashboard, authentication (student/instructor roles), input validation, logging, and the weekly integration build. Works from data contracts and mock data until hardware is ready. |
| 3 | **Alaa Ahmed** (2301054) | **Computer Vision Tracking** | Camera calibration (OpenCV). Marker design and mounting (ArUco on the handpiece and on the typodont). Real-time pose estimation, tool-tip position in the tooth frame, confidence and invalid-data flags, jitter filtering. |
| 4 | **Lamees Mamdouh** (2301176) | **Kinematics & Sensor Fusion** | Coordinate transforms (camera → tooth → AR). Angle (pitch/yaw/roll) and speed computation. Fuse optical pose with IMU (Kalman/complementary filter). Occlusion and drift handling. Output of the clean `state` stream. |
| 5 | **Ahmed Eid** (2301027) | **Dental Workflow, Feature Extraction & Rule-based Scoring** | Work with the dental specialist: procedure, target outline, thresholds, rubric. Feature extraction from the `state` stream. Rule-based scorer v1 and error messages. Record the expert/novice dataset. Test plan and the comparison of system score vs instructor score. |
| 6 | **Amir Gomaa** (2301060) | **AI / ML Assessment** | Dataset pipeline and labeling with Ahmed Eid. Error-type classifier and skill-level model. Compare against v1 rules. Model export (ONNX), adaptive-difficulty recommendation (stretch). |
| 7 | **Adham Badr** (2301302) | **AR Application & Dashboard UI** | Unity Android app for the XREAL glasses (XREAL SDK) and a monitor version for development. Overlay of target zone, tool-tip marker, live warnings, session start/stop. The **alignment step** that anchors the overlay to the typodont. Student and instructor dashboard UI (history, charts, reports). |
| 8 | **Mariam Saad** (2301233) | **3D Digital Twin** | Tooth 3D model with layers (enamel, dentin, pulp). Target region mesh. Estimated material-removal visualization from tool-tip trajectory. Green/yellow/red heatmap. Real-time mesh update. Working inside Adham's Unity project. |

**Honest note:** the digital twin shows the *estimated* removal from the tracked tool tip. It is not a measurement of the real tooth.

### Dependency chain

Nasr (raw sensor data) and Alaa (pose) → Lamees (fusion) → Anas (backend) → Eid / Amir (scoring) → Adham + Mariam (AR display).
Nasr's data contracts come first, in week 1–2, so everyone can work with mock data and nobody waits for hardware.

## 7. Timeline (15 weeks)

| Weeks | Milestone | Done when |
|---|---|---|
| 1–2 | **M0 Definition** | Procedure + rubric approved by the specialist. Data contracts frozen. Hardware parts ordered. Mock data generator ready. |
| 3–5 | **M1 Data in** | ESP32 streams force and IMU to the backend. Camera tracks markers. Both visible in a debug view. |
| 6–8 | **M2 Fused state** | Fused tool-tip pose + force + angle in the tooth frame. First digital twin shown in Unity on live video. |
| 9–11 | **M3 Scoring v1** | Session recorded, rule-based score and error messages shown in AR and in the dashboard. |
| 12–13 | **M4 Integration** | End-to-end demo on the real rig. ML model v2 compared with v1. |
| 14–15 | **M5 Evaluation** | Tests with the specialist/instructor, report, final demo. Headset port only if time remains. |

Rule for the team: **integration build every week.** Nothing is "done" until it runs in the integrated system.

## 8. Risks

| Risk | Mitigation |
|---|---|
| Marker occlusion by the hand | Several markers on the handpiece, IMU fallback, mark invalid data |
| Load cell measures force at the model support, not at the bur tip | Say so in the report. Calibrate with known weights and report the error |
| No expert dataset | Record our own with the specialist. Use v1 rules as the main scorer |
| Hardware delays | Mock data generator from week 1 so software never waits |
| Glasses SDK or anchoring problems | Build and demo on monitor AR first. Test the alignment step early (week 3–5) on a borrowed or purchased unit. Quest 3 as backup |
| Glasses host device incompatible | Confirm the host (Beam Pro or supported phone) before ordering. Buy both together |
| Overlay drifts from the real tooth | One-time alignment per session, re-align button, fixed typodont, report the measured offset honestly |
| Doctor's VR/AR confusion | One yes/no question (section 2) |

## 9. Consistency checklist (before submitting any file)

- [ ] Title is consistent across all forms: "AI-Powered Physical Dental Training and Skill Assessment System with Smart-Glasses Feedback" (DentAR)
- [ ] Team size is 8, matching `Project Selection Form Finalll.docx`
- [ ] Display is XREAL Air 2 Ultra AR smart glasses + Android host (monitor AR as dev/fallback)
- [ ] Fixed overhead tracking camera is listed as **required for MVP** (not optional) and no raw glasses-camera access is claimed
- [ ] No sEMG, gesture, finger or rehabilitation text left from the old template
- [ ] Each student's report lists only that student's module from section 6
