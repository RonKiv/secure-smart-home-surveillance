# Secure Smart Home Surveillance Stack

A self-hosted, Docker-composed smart-home surveillance stack: **Frigate** for AI person detection, **Mosquitto** as the MQTT event bus, and **Home Assistant** as the control hub — plus a Python script that simulates a live RTSP camera from a video file so the whole pipeline can be developed and demoed without physical cameras.

```
┌──────────────────┐   RTSP    ┌────────────────┐   MQTT   ┌────────────────┐
│ stream_camera.py │ ────────► │  Frigate (AI    │ ───────► │ Mosquitto      │
│ (simulated cam)  │           │  person detect) │          │ (event broker) │
└──────────────────┘           └────────────────┘          └───────┬────────┘
                                                                    │
                                                          ┌─────────▼────────┐
                                                          │  Home Assistant  │
                                                          │  (automation hub)│
                                                          └──────────────────┘
```

## Components

| Service | Image | Purpose |
|---|---|---|
| `mqtt_broker` | `eclipse-mosquitto:2.0` | Event bus between Frigate and Home Assistant (ports 1883/9001) |
| `frigate_ai` | `blakeblackshear/frigate:stable` | Runs person detection (CPU detector) on the camera feed; web UI on port 5001 |
| `smart_home` | `home-assistant:stable` | Smart-home dashboard and automations; web UI on port 8123 |

`stream_camera.py` loops a local video file and broadcasts it as an RTSP live feed via FFmpeg, which Frigate consumes as `dummy_camera`.

## Run it

Requires Docker (Compose v2), Python 3, OpenCV, and FFmpeg:

```bash
pip install -r requirements.txt      # opencv for the camera simulator
docker compose up -d
```

Drop any test clip in this folder as `sample_walk.mp4`, then start the simulated camera:

```bash
python stream_camera.py
```

- Frigate UI: <http://localhost:5001>
- Home Assistant: <http://localhost:8123> (create your own local account on first launch)

## Security notes (demo configuration)

This stack is configured for **local development/demo use**:

- Mosquitto allows anonymous connections (`allow_anonymous true`). For any real deployment, enable authentication and TLS.
- No secrets are committed — Home Assistant credentials and runtime state (`homeassistant/`, `mosquitto/data`, `frigate/storage`) are gitignored and created locally on first run.

## Status / known gaps

- Home Assistant automations (e.g. alert on person detection) are not included — the committed config is the default skeleton.
- Sample video not included; bring your own `sample_walk.mp4`.
- CPU-only detection; no Coral/GPU accelerator config.

## License

MIT — see [LICENSE](LICENSE).
