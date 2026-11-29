# BMW i3 (I01) — BeamNG.drive Mod

A realistic **BMW i3 120Ah** (RWD BEV) mod for Beamng.drive, generated from Python scripts and tuned against real BMW i3 specs and real-world driving feel.

## Current Status

**Driving physics are dialed in and tested in-game:**
- **Powertrain:** 125 kW / 250 Nm rear electric motor, 9.665:1 single-speed reduction, 150 km/h top speed limiter, 37.9 kWh usable battery, and BeamNG 0.40 one-pedal regen (~50 kW peak).
- **Chassis & Suspension:** 1,270 kg DIN unladen weight, 48/52 weight split, crash-capable CFRP/aluminum structure, factory camber/toe alignment, front-biased sway bars, and 155/70R19 tires (~0.83 g cornering).
- **Electronics & Steering:** DSC / ARB traction control with Comfort, DTC, and DSC Off drive modes, AVAS pedestrian warning, speed-sensitive EPS, and clean FFB.

**Next**
- Opening coach doors (no B-pillar), frunk hood, and tailgate
- Working lights & emissive materials
- Digital instrument cluster & center display
- Motor whine & door/latch audio
- BMW paint presets, exterior details, and `i3s` variant

## Quick Start

### 1. One-time setup
```bash
python3 -m venv .venv
.venv/bin/pip install numpy scipy trimesh pycollada pillow
```

### 2. Build & validate
```bash
sh tools/build.sh
sh tools/validate.sh
```
This generates all JBeam files, runs the offline drop/crash physics checks, and packages `build/bmwi3_test.zip`.

*(To include the optional console telemetry logger `bmwi3_debug.lua`, run `BMWI3_DEBUG_LUA=1 sh tools/build.sh`.)*

### 3. Install in BeamNG
Copy `build/bmwi3_test.zip` into your BeamNG `mods/` folder, replacing the previous zip on each build.
