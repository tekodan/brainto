# AGENTS.md

## Project Overview

ESP32-based automatic cat feeder (**Comedero Automático para Gata**) with scheduled NTP feedings (up to 4/day), embedded web UI and REST API, manual dispense button, optional HX711 5 kg load cell, and custom 3D-printable rotary-drum enclosure parts designed for a Prusa MK3S+.

## Directory Structure

- `platformio.ini` — PlatformIO configuration (`esp32dev`, Arduino framework, LittleFS, `ArduinoJson ^7.0.4`, `ESP32Servo ^3.0.5`, `HX711 ^0.7.5`).
- `src/main.cpp` — Complete ESP32 firmware: WiFi/AP manager (`Comedero-Gata`), WebServer + REST API (`/api/status`, `/api/schedule`, `/api/feed`, `/api/tare`), NTP time sync, NVRAM `Preferences` persistence, servo control, manual button with 1-minute cooldown, and HX711 reading.
- `include/` — PlatformIO headers directory (currently empty).
- `3d/` — Parametric 3D-printable rotary-drum mechanism and enclosure:
  - `generate.py` — Parametric Python generator (`trimesh`, `manifold3d`, `scipy`) producing all 7 STL files.
  - `render_preview.py` / `preview.png` — Preview renderer and rendered image.
  - `drum.stl`, `servo_adapter.stl`, `hopper.stl`, `hopper_lid.stl`, `base.stl`, `esp32_tray.stl`, `esp32_lid.stl` — Exported STL parts.
  - `README.md` — Print orientation, MK3S+ slicer settings, assembly, and tuning notes.
- `README.md` — Hardware BOM, pinout diagram, usage, and calibration guide.

## Hardware & Pinout (`src/main.cpp`)

- **Board:** ESP32 DevKit (`esp32dev`), `monitor_speed = 115200`, `upload_speed = 921600`.
- **Servo (SG90 / MG996R):** `GPIO 13` (power servo from external 5V 2A supply with shared GND; do not draw stall current from the ESP32 regulator).
- **HX711 Load Cell (optional):** `DT = GPIO 26`, `SCK = GPIO 27`.
- **Manual Button:** `GPIO 14` (internal pull-up to GND).
- **Status LED:** `GPIO 2`.
- **Optional Relay:** `GPIO 25`.

## Developer Commands

```bash
# Build, flash, and monitor ESP32 firmware (PlatformIO)
pio run
pio run -t upload
pio device monitor

# Regenerate 3D STL parts after editing parameters in 3d/generate.py
cd 3d
uv run --with trimesh --with manifold3d --with scipy python generate.py
```

## Conventions & Gotchas

- **Gitignored build artifacts:** `.pio/` is excluded in `.gitignore` — never commit PlatformIO build caches.
- **Calibration constants in `src/main.cpp`:** `GMT_OFFSET` (currently `-21600`, Mexico Central), `DST_OFFSET`, servo open/close angles (`feederServo.write(...)`), dispense delay, and `SCALE_FACTOR` must be tuned for the physical unit.
- **3D tolerances:** Edit dimensions at the top of `3d/generate.py` (e.g., `SG90_SPLINE_D`, `WIN_CHORD`, `WIN_LEN`) after measuring the physical servo/ESP32, then regenerate STLs rather than hand-editing meshes.
- **Default AP credentials:** SSID `Comedero-Gata`, password `miau12345`, setup portal at `192.168.4.1`.
- **Language:** Comments and documentation are in Spanish.
