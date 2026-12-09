# AGENTS.md

## Project Overview

Hardware and software reference project for converting an **Original Prusa i3 MK3S+** (Einsy Rambo / `atmega2560`, 24V) to **Klipper** hosted on an **Orange Pi Zero 2W**. Currently contains the planning, wiring, flashing, and calibration guide; Klipper configuration files (e.g., `printer.cfg`) will be added here as the build progresses. test

## Directory Structure

- `proyecto_klipper_mk3s.md` — Complete hardware BOM, 24V→5V power wiring, Einsy Rambo physical fitment notes, Armbian/KIAUH install steps, firmware build/flash instructions, and ADXL345 Input Shaper calibration guide.
- `README.md` — Spanish project overview and quick reference.

## Hardware & Software Stack

- **Printer / MCU:** Original Prusa i3 MK3S+, Einsy Rambo (`atmega2560`, 24V PSU), E3D V6 0.4 mm nozzle (future upgrade: CHT 0.4 mm).
- **Klipper Host:** Orange Pi Zero 2W (65 × 30 mm) running Armbian CLI/Server on microSD (16–32 GB).
- **Power:** 12–24V car adapter with QC 3.0 USB-A output (5V/3A) wired directly to the 24V PSU terminals.
- **Calibration Sensor:** ADXL345 accelerometer (USB or SPI on OPi 40-pin header).
- **Software:** Klipper, Moonraker, Mainsail (or Fluidd), installed via KIAUH.

## Key Commands (Run on Orange Pi via SSH)

```bash
# Compile Klipper firmware for Einsy Rambo (Atmel AVR ATmega -> atmega2560)
cd ~/klipper
make clean && make menuconfig && make

# Identify USB serial port and flash
ls /dev/serial/by-id/*
sudo service klipper stop
make flash FLASH_DEVICE=/dev/serial/by-id/<PRUSA_SERIAL_ID>
sudo service klipper start
```

## Conventions & Gotchas

- **Never power the Orange Pi Zero 2W from the Einsy Rambo J19 header:** its 5V regulator is insufficient for the H618 and causes brownouts. Always use the dedicated 24V→5V USB-A adapter and connect Einsy via USB-C OTG to USB-B (data-capable cable).
- **Use USB-A (not USB-C PD) on the car adapter:** The 12–24V car adapter's QC 3.0 18W/22W USB-A port outputs stable 5V/3A without PD negotiation issues. Solder 18–20 AWG leads to the disassembled PCB (`+24V` = center spring, `GND` = side tabs), insulate with heat-shrink, and zip-tie **outside** the Einsy box near the 24V PSU to avoid overheating the OPi.
- **Verify 5V output with a multimeter** before connecting the Orange Pi, and always run **Shutdown** from Mainsail/Fluidd before turning off the Prusa main power switch to protect the microSD.
- **Einsy enclosure fitment & cooling:** Although OPi Zero 2W is `65 × 30 mm` (same as RPi Zero), its USB-C ports, bottom microSD, and external U.FL Wi-Fi antenna do not fit the stock `RPi-Zero-frame`. Print a modified/ventilated Einsy cover, add a low-profile aluminum heatsink to the H618, and mount the U.FL antenna on plastic away from metal.
- **ADXL345 SPI voltage & mounting:** Connect `VCC` to Pin 1 (**3.3V**), never 5V (`GND`→20, `MOSI`→19, `MISO`→21, `SCLK`→23, `CS`→24; requires soldering 40-pin header pins and enabling SPI in `orangepi-config`). If using a USB ADXL345, attach it temporarily via a USB-C hub on the OTG port. Mount rigidly (never soft duct tape; isolate PCB back on PEI bed; raise Z `80–100 mm`) for ~5 min/axis (extruder for X, bed for Y), then remove.
- **Blank LCD after flashing:** expected until `printer.cfg` is loaded; original Prusa firmware can always be restored via PrusaSlicer.
- **Language:** Documentation is maintained in Spanish.

## Upgrade Plan, Mechanical Setup & Next Steps

- **OS choice:** Headless **Armbian CLI/Server** (Debian/Ubuntu) on 16–32 GB microSD; fall back to official Orange Pi Debian Server image if Armbian Wi-Fi fails.
- **Phased upgrade order:**
  1. Complete Klipper + ADXL345 Input Shaper + Pressure Advance tuning on the **stock E3D V6 0.4 mm brass nozzle** first (cleaner baseline retractions; target `2,500–3,500 mm/s²` accel, `100–150 mm/s`, ~30–50% faster prints).
  2. Only after stable tuning, swap in the **E3D V6 0.4 mm CHT high-flow brass nozzle** (hot-swap at ~280 °C, keep ~0.5 mm gap to heater block, recalibrate Z-offset; unlocks `~20–24 mm³/s` flow, `160–220 mm/s` infill/inner perimeters).
- **Vibration isolation:** Printer sits on a heavy wooden table resting on a full **EVA gym foam mat** (replaces felt pads to prevent sliding/floor noise). Always run ADXL345 calibration on this final surface. Optional future upgrades: Delta-P fan shroud, concrete paver + foam.
- **Open next steps:** Flash microSD with Armbian → install Klipper/Moonraker/Mainsail via KIAUH → flash Einsy Rambo → create and commit `printer.cfg` (confirm SuperPINDA vs. PINDA v2) → run PID, `PROBE_CALIBRATE` (Z-offset), `BED_MESH_CALIBRATE`, Input Shaper, and Pressure Advance.
