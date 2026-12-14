# Unity AR Application, 3D Digital Twin & Dashboard UI

**Owners:** Adham Badr (2301302 — Unity AR App, XREAL Port & Dashboard UI) | Mariam Saad (2301233 — 3D Digital Twin & Heatmap)

## Scope
- **Adham Badr:** Unity application receiving `/ws/state/{session_id}` over WebSocket; live HUD (Force, Angle, Speed, Score, alerts) and target-area ring. Build **Monitor AR** (webcam background) first, then port the same scene to **XREAL Air 2 Ultra** (Android host + XREAL SDK 3.0+ with 6DoF alignment step). Student/instructor dashboard UI.
- **Mariam Saad:** 3D tooth model segmented into Enamel, Dentin, and Pulp; target zone visualization; green/yellow/red risk heatmap; estimated material-removal visualization synced to live tool-tip coordinates.

## Sprint 1 (Zero Hardware)
Adham connects Unity webcam AR + HUD to Anas's WebSocket; Mariam delivers the 3D molar tooth + dynamic risk heatmap inside the shared Unity project.
