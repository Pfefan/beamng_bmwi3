# BMW i3 (I01) — BeamNG.drive

BMW i3 120Ah (I01 LCI, RWD BEV) mod for BeamNG.drive 0.40/0.41. All JBeam parts, materials, and configs are generated from Python scripts under `tools/`.

## Status

Done and tested in-game:
- Powertrain: 125 kW / 250 Nm rear motor, 9.665:1 final drive, 150 km/h limiter, 37.9 kWh usable battery, one-pedal regen (~50 kW / ~0.18 g), selectable open / LSD / welded rear diff.
- Chassis, suspension & tires: 1,270 kg DIN (48/52), CFRP/aluminum crash structure, factory camber/toe alignment, staggered 155/175 Ecopia EP500 (default), 155 square EP500, and 155 Blizzak LM-500 winter tires.
- Electronics & brakes: MK100 4-channel 100 Hz ABS, DSC / ARB traction control, Comfort / DTC / DSC Off (Roller mode, DSC + ABS off) drive modes, thermal disc brakes (280 mm vented F / solid R).
- Body & closures: opening coach doors, frunk hood, and tailgate with latches/struts; detachable front bumper, fenders, and side mirrors; breakable glass & lamp lenses; full exterior LED lighting; 4 interior worlds + 3 dash trims + 2 wheel styles + 9 factory paints.

WIP / TODO:
- Aerodynamic drag calibration (Cd 0.29) and speed-progressive EPS / FFB tuning
- Digital instrument cluster & iDrive screen
- EV motor whine & AVAS audio
- `i3s` variant

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install numpy scipy trimesh pycollada pillow
```

## Build & Validate

```bash
sh tools/build.sh            # generate JBeam/materials, run offline physics gates, pack build/bmwi3_test.zip
sh tools/build.sh --reexport # re-export DAEs/textures first, then build
sh tools/validate.sh         # verify DAE XML, mesh/material wiring, 3D clearances, and zip hygiene
```

Env flags:
- `BMWI3_DEBUG_LUA=0` — omit `bmwi3_debug.lua` from the zip (included by default during dev)
- `BMWI3_DEV=1` — append the JBeam hash `[xxxxxxx]` to the in-game config name

Copy `build/bmwi3_test.zip` into BeamNG's `mods/` folder.
