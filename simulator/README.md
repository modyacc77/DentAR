# Mock Hardware Simulator

**Owner:** Ahmed Nasr (2301044)

Simulates the ESP32 `sensor` WebSocket stream (`100 Hz`) so all software modules can develop and test before hardware is purchased.

## Setup & Run
```bash
pip install -r simulator/requirements.txt

# Dry-run test (no backend server required)
python simulator/mock_esp32.py --dry-run --scenario demo --duration 3

# Stream to Anas's FastAPI WebSocket endpoint
python simulator/mock_esp32.py --url ws://127.0.0.1:8000/ws/sensor --scenario demo
```

Scenarios: `normal`, `high_force`, `demo` (cycles normal → high force → angle tilt every 10s).
