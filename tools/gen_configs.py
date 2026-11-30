#!/usr/bin/env python3
"""Writes info.json plus one .pc + info_<config>.json per test configuration into <outdir>.
File names carry no version; the in-game config label shows a build ID (hash of the generated jbeam files)."""
import sys, json, os, glob, hashlib
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BUILD_ID = hashlib.sha1(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(os.path.join(OUT, '*.jbeam'))))).hexdigest()[:7]
BASE = {
    "bmwi3_suspension_F": "bmwi3_suspension_F",
    "bmwi3_wheeldata_F": "bmwi3_wheeldata_F",
    "bmwi3_suspension_R": "bmwi3_suspension_R",
    "bmwi3_wheeldata_R": "bmwi3_wheeldata_R",
    "bmwi3_engine": "bmwi3_motor_R",
    "bmwi3_differential_R": "bmwi3_differential_R",
    "bmwi3_finaldrive_R": "bmwi3_finaldrive_R",
    "bmwi3_halfshafts_R": "bmwi3_halfshafts_R",
    "bmwi3_battery": "bmwi3_battery_120",
    "bmwi3_interior": "bmwi3_interior",
    "bmwi3_DSE": "bmwi3_DSE",
    "bmwi3_body": "bmwi3_body",
    "bmwi3_interior_mesh": "bmwi3_interior_mesh",
    "bmwi3_door_FL": "bmwi3_door_FL",
    "bmwi3_door_FR": "bmwi3_door_FR",
    "bmwi3_door_RL": "bmwi3_door_RL",
    "bmwi3_door_RR": "bmwi3_door_RR",
}
DRIVETRAIN_CHILD_SLOTS = ("bmwi3_differential_R", "bmwi3_finaldrive_R", "bmwi3_halfshafts_R")
INERT = {"bmwi3_engine": "bmwi3_motor_R_inert", **{s: None for s in DRIVETRAIN_CHILD_SLOTS}}
CONFIGS = [
    ("torquefix", "Torque reaction fixed (v10)", "Session 10 fix: rear torque reaction spans 3 structures. Rear subframe added; motor cube anchored to subframe. Halfshaft beams added. Brake caliper arm 0.165 m. This is the working-prototype default.", {}),
]
DEFAULT_CONFIG = "torquefix"
DEFAULT_CONFIG = "torquefix"
PAINT = "Test Grey"
info = {
    "Author": "BMW i3 BeamNG project", "Body Style": "Hatchback", "Brand": "BMW", "Country": "Germany",
    "Name": "i3 Chassis Test", "Type": "Car", "defaultPaintName1": PAINT, "default_pc": f"bmwi3_{DEFAULT_CONFIG}",
    "paints": {PAINT: {"baseColor": [0.48, 0.50, 0.53, 1.0], "clearcoat": 0.2, "clearcoatRoughness": 0.3, "metallic": 0.25, "roughness": 0.65}},
}
def dump(obj, fn):
    with open(os.path.join(OUT, fn), 'w') as f: json.dump(obj, f, indent=2); f.write('\n')
dump(info, "info.json")
for key, title, desc, over in CONFIGS:
    parts = dict(BASE)
    for slot, part in over.items():
        if part is None: parts.pop(slot, None)
        else: parts[slot] = part
    name = f"bmwi3_{key}"
    dump({"format": 2, "model": "bmwi3", "parts": parts}, f"{name}.pc")
    dump({"Config Type": "Custom", "Configuration": f"{title} [{BUILD_ID}]", "Description": desc,
          "Drivetrain": "RWD", "Fuel Type": "Battery", "defaultPaintName1": PAINT}, f"info_{name}.json")
    print(name, BUILD_ID)