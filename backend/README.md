# Backend, Edge Gateway & Integration

**Owner:** Anas Ehab (2301064)

## Scope
- **PC Edge Gateway:** WebSocket ingest for `/ws/sensor` and `/ws/pose`, HMAC device verification, timestamp sync, Pydantic validation.
- **Session & Data Services:** FastAPI REST + WebSocket hub (`/ws/state/{session_id}`), SQLite (dev) / PostgreSQL (prod), session logging & summary endpoints.
- **Security:** Role-based JWT authentication (`student`, `instructor`, `admin`) and strict payload validation.
- **Weekly Integration:** Maintain runnable `main` branch connecting all modules.

## Sprint 1 (Zero Hardware)
Implement `/ws/sensor` + SQLite session storage and verify against `python simulator/mock_esp32.py`.
