"""
DentAR Mock ESP32 Hardware Simulator
Streams realistic 100 Hz force + IMU packets matching contracts/data_contracts.md
so Backend, Sensor Fusion, Scoring, and Unity AR can run without physical hardware.

Usage:
  1) Local stdout/dry-run (no backend needed yet):
     python simulator/mock_esp32.py --dry-run --scenario demo --duration 5

  2) Stream to FastAPI WebSocket backend:
     python simulator/mock_esp32.py --url ws://127.0.0.1:8000/ws/sensor --scenario demo
"""

import argparse
import asyncio
import hashlib
import hmac
import json
import math
import os
import random
import time


def build_auth_headers(device_id: str, secret: str) -> dict:
    ts = str(int(time.time()))
    sig = hmac.new(
        secret.encode("utf-8"),
        f"{device_id}:{ts}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return {
        "X-Device-Id": device_id,
        "X-Timestamp": ts,
        "X-Signature": sig,
    }


def generate_sample(seq: int, elapsed_s: float, scenario: str, device_id: str, session_id: str) -> dict:
    # Base gentle hand motion + noise
    base_force = 1.2 + 0.35 * math.sin(elapsed_s * 1.5) + random.gauss(0, 0.05)
    tilt_ax = 0.25 * math.sin(elapsed_s * 0.9) + random.gauss(0, 0.02)
    tilt_ay = 0.20 * math.cos(elapsed_s * 0.7) + random.gauss(0, 0.02)

    if scenario == "high_force":
        base_force = 3.1 + 0.25 * math.sin(elapsed_s * 2.0) + random.gauss(0, 0.08)
    elif scenario == "demo":
        # Cycles: 0-4s normal, 4-7s high force warning, 7-10s angle tilt, repeats every 10s
        phase = elapsed_s % 10.0
        if 4.0 <= phase < 7.0:
            base_force = 2.9 + 0.3 * math.sin(elapsed_s * 3.0) + random.gauss(0, 0.06)
        elif 7.0 <= phase < 10.0:
            tilt_ax = 3.2 + random.gauss(0, 0.08)

    force_n = max(0.0, round(base_force, 3))
    overload = force_n > 8.0

    return {
        "type": "sensor",
        "device_id": device_id,
        "session_id": session_id,
        "seq": seq,
        "t_ms": int(time.time() * 1000),
        "force_n": force_n,
        "overload": overload,
        "imu": {
            "ax": round(tilt_ax, 3),
            "ay": round(tilt_ay, 3),
            "az": round(9.81 + random.gauss(0, 0.03), 3),
            "gx": round(1.5 * math.cos(elapsed_s * 1.2) + random.gauss(0, 0.15), 3),
            "gy": round(-1.1 * math.sin(elapsed_s * 1.1) + random.gauss(0, 0.15), 3),
            "gz": round(0.4 * math.sin(elapsed_s * 0.5) + random.gauss(0, 0.1), 3),
        },
        "valid": True,
    }


async def run_simulator(args: argparse.Namespace) -> None:
    interval = 1.0 / args.rate
    start = time.monotonic()
    seq = 0

    if args.dry_run:
        print(f"[DRY-RUN] Generating '{args.scenario}' stream at {args.rate} Hz...")
        while args.duration <= 0 or (time.monotonic() - start) < args.duration:
            seq += 1
            sample = generate_sample(seq, time.monotonic() - start, args.scenario, args.device_id, args.session_id)
            if seq % max(1, int(args.rate // 5)) == 0:  # Print 5 samples/sec to keep console readable
                print(json.dumps(sample))
            await asyncio.sleep(interval)
        print(f"[DRY-RUN] Done. Emitted {seq} samples.")
        return

    try:
        import websockets
    except ImportError:
        raise SystemExit("Install dependencies first: pip install -r simulator/requirements.txt")

    headers = build_auth_headers(args.device_id, args.secret) if args.secret else {}
    print(f"[WS] Connecting to {args.url} as {args.device_id} (scenario='{args.scenario}', {args.rate} Hz)...")
    async with websockets.connect(args.url, additional_headers=headers) as ws:
        print("[WS] Connected. Streaming packets (Ctrl+C to stop)...")
        while args.duration <= 0 or (time.monotonic() - start) < args.duration:
            seq += 1
            sample = generate_sample(seq, time.monotonic() - start, args.scenario, args.device_id, args.session_id)
            await ws.send(json.dumps(sample))
            await asyncio.sleep(interval)


def main() -> None:
    parser = argparse.ArgumentParser(description="DentAR Mock ESP32 Sensor Streamer")
    parser.add_argument("--url", default="ws://127.0.0.1:8000/ws/sensor", help="Backend WebSocket URL")
    parser.add_argument("--rate", type=float, default=100.0, help="Sampling rate in Hz (default: 100)")
    parser.add_argument("--scenario", choices=["normal", "high_force", "demo"], default="demo")
    parser.add_argument("--device-id", default="esp32-sim-01")
    parser.add_argument("--session-id", default="sess_dev_001")
    parser.add_argument("--secret", default=os.getenv("DENTAR_DEVICE_SECRET", ""), help="Optional HMAC shared secret")
    parser.add_argument("--duration", type=float, default=0.0, help="Seconds to run (0 = infinite)")
    parser.add_argument("--dry-run", action="store_true", help="Print samples locally without connecting to a server")
    args = parser.parse_args()
    try:
        asyncio.run(run_simulator(args))
    except KeyboardInterrupt:
        print("\nStopped by user.")


if __name__ == "__main__":
    main()
