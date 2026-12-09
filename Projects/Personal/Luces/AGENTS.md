# AGENTS.md

## Project Overview

Autonomous ESP32 firmware (**PlatformIO / Arduino framework**) that connects to Wi-Fi, syncs time via NTP (GMT-5), computes local sunset for Pasto, Nariño (Colombia) using a NOAA approximation, and controls all nearby **ELK-BLEDOB / MELK-** LED strips over BLE.
- **Stack**: C++ (Arduino on `espressif32`, board `esp32dev`), PlatformIO (`platformio.ini`), plus a standalone Python BLE test script (`test_tira.py` using `bleak`).

## Directory Structure

```text
Luces/
├── platformio.ini   # PlatformIO env (esp32dev, huge_app.csv, 115200 baud, /dev/ttyUSB0)
├── src/
│   └── main.cpp     # All firmware logic: Wi-Fi/NTP, NOAA sunset, BLE scan/write, serial CLI
├── test_tira.py     # PC-side Python/bleak script to test 9-byte ELK-BLEDOB GATT commands
└── README.md        # Hardware notes, interference gotchas, strip reset procedure
```

## Developer Commands

```bash
# Build firmware
~/.local/bin/pio run

# Build & flash to ESP32 (/dev/ttyUSB0)
~/.local/bin/pio run -t upload

# Open serial monitor (115200 baud, interactive terminal required)
~/.local/bin/pio device monitor

# Test BLE commands directly from Linux PC (requires bleak)
python3 test_tira.py
```

### Serial Console Commands (115200 baud)

While running, send newline-terminated commands over serial:
- `test` — turns all strips OFF, waits 2s, turns all ON, returns to `auto`
- `on` — manual ON override
- `off` — manual OFF override
- `auto` — return to sunset-to-off-time schedule

## Configuration (`src/main.cpp`)

Constants at the top of `src/main.cpp`:
- `WIFI_SSID` / `WIFI_PASS` — local Wi-Fi credentials (do not publish to public remotes)
- `LAT` / `LON` — `1.2078`, `-77.2779` (Pasto, Nariño)
- `TZ_OFFSET` — `-5` (GMT-5, no DST)
- `MINUTOS_ANTES_ATARDECER` — `15` (turns on 15 min before sunset)
- `HORA_APAGADO` / `MIN_APAGADO` — `23:00` (note: `README.md` mentions `23:30`, `main.cpp` is the source of truth)
- `FORZAR_COLOR_CALIDO` — `false` (when `false`, preserves each strip's existing color on `ON`)

## Gotchas

- **Rotating MAC addresses**: ELK-BLEDOB strips rotate their BLE MAC after power cycles. Discovery must stay name/service-based (`esTiraELK`: prefix `ELK-`/`MELK-` or service UUID `fff0`), never hardcoded MACs.
- **Reusable `BLEClient*`**: Never `delete` and recreate `BLEClient` in the scan loop—it crashes the ESP32 BLE stack. Keep the single global `clienteBLE` instance.
- **9-byte ELK protocol**: Commands written to GATT characteristic `fff3` (service `fff0`, write without response) must be 9 bytes (`0x7E ... 0xEF`), not 8 bytes.
- **Partition table**: BLE + Wi-Fi exceeds the default app partition; keep `board_build.partitions = huge_app.csv` in `platformio.ini`.
- **BLE watchdog & retry cadence**: Re-runs every 30s (10s if any strip failed to connect) and calls `ESP.restart()` if >2 hours pass with zero successful BLE connections.
- **RF/hardware quirks**: Active phone Bluetooth (duoCo app) stops strips from advertising; powering the ESP32 from a PC USB3 port degrades BLE reception (use a wall charger).
- **Linux serial & PlatformIO setup**: The ESP32 enumerates as CH340 at `/dev/ttyUSB0` (`/dev/serial/by-id/usb-1a86_USB_Serial-if00-port0`). If serial access returns `Permission denied`, run `sudo chmod 666 /dev/ttyUSB0` on the host. Install PlatformIO CLI via `uv tool install platformio` (`~/.local/bin/pio`). Local IDE/LSP warnings on `BLEDevice.h` are editor noise—trust `pio run`.

## Hardware, BLE Protocol & Field Findings

- **Address-type preservation**: Connect using `clienteBLE->connect(&dev)` (passing `BLEAdvertisedDevice*`), not `dev.getAddress()`, so BLE random/rotating address types are preserved.
- **Discovered strip models**: Active scan (`setInterval(100)`, `setWindow(99)`, 8s window) logs `Escaneo: X BLE en rango, Y tiras encontradas` with MAC + RSSI. In addition to `ELK-BLEDOB`, one unit advertises as `FS-3C0DFC` (matched via service UUID `fff0`).
- **RSSI-prioritized retry strategy**: Firmware sorts discovered strips from strongest to weakest RSSI and caps retries (`2` retries normally, `1` if `<= -95 dBm`). Previously, attempting weak strips (`-100 dBm`) first with 6 retries blocked the cycle for ~60s before reaching nearby strips.
- **Unrelated USB desk lamp**: The host's USB desk lamp is power-only (no USB data lines, invisible to `lsusb`) and cannot be controlled by software or this ESP32.
- **Current field status & next steps**: 2 of 3 strips respond reliably (`FS-3C0DFC` ~`-44 dBm`, `ELK-BLEDOB` ~`-66 dBm`), while the farthest `ELK-BLEDOB` sits at `-81` to `-96 dBm` when powered from PC USB. Flash the latest RSSI-sorted `src/main.cpp` (`~/.local/bin/pio run -t upload`), verify with `test` over serial, and deploy the ESP32 on a wall charger positioned centrally between all 3 strips.
