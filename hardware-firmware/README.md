# Hardware & ESP32 Firmware

**Owner:** Ahmed Nasr (2301044)

## Scope
- Select and wire the typodont **Load Cell + HX711** amplifier and handpiece **IMU (MPU6050/MPU9250)**.
- Build mechanical mounts (typodont base with overload stop + handpiece mount for IMU and ArUco markers).
- Write ESP32 firmware streaming `sensor` packets at 100 Hz matching `contracts/data_contracts.md`.
- Implement calibration routines (known-weight force calibration + IMU bias zeroing) and HMAC-SHA256 device auth.

## Until Hardware Arrives
Use `../simulator/mock_esp32.py` to supply live 100 Hz telemetry to the rest of the team.
