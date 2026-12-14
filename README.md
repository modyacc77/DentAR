# DentAR — AI-Powered Physical Dental Training & Skill Assessment System

**Al-Ryada University for Science and Technology (RST)** — Faculty of Computers & AI  
**Course:** Graduation Project 1 & 2 (CCS460) | **Academic Year:** 2026–2027  
**Supervisors:** Dr. Ahmed Shehata | Eng. Ahmed Elsayed

---

## Overview

DentAR combines real hands-on practice on a physical dental typodont jaw (with replaceable artificial teeth) with force and inertial (IMU) sensing, fixed-camera optical tracking, AI-based skill assessment, and Augmented Reality (AR) smart-glasses feedback (**XREAL Air 2 Ultra**, with a monitor AR mode for development and demo fallback).

- **Single Source of Truth:** [docs/DentAR_Master_Plan.md](docs/DentAR_Master_Plan.md)
- **Interface & Protocol Spec:** [contracts/data_contracts.md](contracts/data_contracts.md)

## Repository Structure & Module Ownership

| Folder | Owner | Responsibility |
|---|---|---|
| `contracts/` | Ahmed Nasr | System data contracts (JSON/WebSocket schemas, time sync, telemetry security) |
| `hardware-firmware/` | Ahmed Nasr | Load cell + HX711, IMU, typodont/handpiece mounts, ESP32 firmware & calibration |
| `simulator/` | Ahmed Nasr | Mock ESP32 WebSocket streamer (lets the whole team build & test without hardware) |
| `cv-tracking/` | Alaa Ahmed | Fixed overhead camera calibration (OpenCV) & ArUco marker pose tracking |
| `sensor-fusion/` | Lamees Mamdouh | Coordinate transforms, Kalman/complementary camera–IMU fusion, occlusion handling |
| `backend/` | Anas Ehab | PC Edge Gateway, FastAPI REST/WebSocket backend, DB, auth, weekly integration |
| `scoring-ai/` | Ahmed Eid & Amir Gomaa | Dental workflow rubric, feature extraction, v1 rule-based scorer & v2 ML classifier |
| `unity-ar/` | Adham Badr & Mariam Saad | Unity AR app (monitor AR → XREAL Air 2 Ultra), 3D Digital Twin tooth & heatmap, dashboard UI |

## Git Branching Rules (Mandatory for All 8 Members)

1. **Never push directly to `main`.** `main` always stays runnable.
2. Work on your own feature branch: `feat/<your-module>/<short-task>` (e.g., `feat/cv/aruco-pen-tracker`).
3. Open a Pull Request (PR) to merge into `main` once your deliverable runs cleanly.
4. **Never commit secrets, API keys, `.env` files, or university forms containing student PII (phone numbers, GPAs).**
5. **Never change a payload field** without updating `contracts/data_contracts.md` first and notifying the team.

## Quick Start (Zero-Hardware Demo Pipeline)

1. Read [contracts/data_contracts.md](contracts/data_contracts.md).
2. Run the mock ESP32 sensor simulator (see [simulator/README.md](simulator/README.md)):
   ```bash
   python simulator/mock_esp32.py --mode demo
   ```
3. Connect `backend/`, `cv-tracking/`, `sensor-fusion/`, `scoring-ai/`, and `unity-ar/` to the agreed local WebSocket endpoints.
