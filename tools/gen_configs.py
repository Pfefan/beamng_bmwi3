#!/usr/bin/env python3
"""Writes info.json plus .pc and info_<config>.json files into <outdir>."""
import sys, json, os, glob, hashlib
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BUILD_ID = hashlib.sha1(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(os.path.join(OUT, '*.jbeam'))))).hexdigest()[:7]
DEV_TAG = f" [{BUILD_ID}]" if os.environ.get("BMWI3_DEV") == "1" else ""

BASE = {
    "bmwi3_DSE": "bmwi3_DSE",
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
    "bmwi3_body": "bmwi3_body",
    "bmwi3_interior_mesh": "bmwi3_interior_mesh",
    "bmwi3_door_FL": "bmwi3_door_FL",
    "bmwi3_door_FR": "bmwi3_door_FR",
    "bmwi3_door_RL": "bmwi3_door_RL",
    "bmwi3_door_RR": "bmwi3_door_RR",
    "bmwi3_tailgate": "bmwi3_tailgate",
    "bmwi3_hood": "bmwi3_hood",
    "bmwi3_bumper_F": "bmwi3_bumper_F",
    "bmwi3_fender_FL": "bmwi3_fender_FL",
    "bmwi3_fender_FR": "bmwi3_fender_FR",
}

CONFIGS = [
    (
        "120ah",
        "i3 120Ah",
        "BMW i3 120Ah (I01 LCI). 125 kW (170 PS) / 250 Nm RWD electric motor, 37.9 kWh usable battery, CFRP LifeDrive body, 1,270 kg DIN.",
        {},
        {
            "Config Type": "Factory",
            "Power": 170,
            "Torque": 250,
            "Weight": 1270,
            "Top Speed": 41.7,
            "0-100 km/h": 7.3,
            "Drivetrain": "RWD",
            "Fuel Type": "Battery",
            "Propulsion": "Electric",
            "Transmission": "Single-Speed",
            "Years": {"min": 2019, "max": 2022},
        },
    ),
    (
        "120ah_sport",
        "i3 120Ah Sports Package (0330)",
        "BMW i3 120Ah (8P21) with factory 0330 Sports Package: -10 mm sport suspension, stiffer front stabiliser bar, and 20-inch Style 431 staggered wheels (175/55R20 F, 195/50R20 R, ET33/ET39) on the 125 kW / 250 Nm drivetrain.",
        {
            "bmwi3_suspension_F": "bmwi3_suspension_F_sport",
            "bmwi3_suspension_R": "bmwi3_suspension_R_sport",
            "bmwi3_swaybar_F": "bmwi3_swaybar_F_sport",
            "bmwi3_wheeldata_F": "bmwi3_wheeldata_F_20_sport",
            "bmwi3_wheeldata_R": "bmwi3_wheeldata_R_20_sport",
        },
        {
            "Config Type": "Factory",
            "Power": 170,
            "Torque": 250,
            "Weight": 1278,
            "Top Speed": 41.7,
            "0-100 km/h": 7.3,
            "Drivetrain": "RWD",
            "Fuel Type": "Battery",
            "Propulsion": "Electric",
            "Transmission": "Single-Speed",
            "Years": {"min": 2019, "max": 2022},
        },
    ),
]
DEFAULT_CONFIG = "120ah"
PAINT = "Solar Orange"

info = {
    "Author": "BMW i3 BeamNG project", "Body Style": "Hatchback", "Brand": "BMW", "Country": "Germany",
    "Name": "i3", "Type": "Car", "Years": {"min": 2019, "max": 2022},
    "defaultPaintName1": PAINT, "default_pc": f"bmwi3_{DEFAULT_CONFIG}",
    "paints": {
        "Solar Orange":        {"baseColor": [0.85, 0.36, 0.08, 1.0], "clearcoat": 1.0, "clearcoatRoughness": 0.06, "metallic": 0.35, "roughness": 0.24},
        "Capparis White":      {"baseColor": [0.88, 0.865, 0.83, 1.0], "clearcoat": 1.0, "clearcoatRoughness": 0.06, "metallic": 0.08, "roughness": 0.24},
        "Fluid Black":         {"baseColor": [0.02, 0.022, 0.026, 1.0], "clearcoat": 1.0, "clearcoatRoughness": 0.06, "metallic": 0.12, "roughness": 0.24},
        "Mineral Grey":        {"baseColor": [0.22, 0.23, 0.25, 1.0], "clearcoat": 1.0, "clearcoatRoughness": 0.06, "metallic": 0.50, "roughness": 0.24},
        "Ionic Silver":        {"baseColor": [0.68, 0.70, 0.73, 1.0], "clearcoat": 1.0, "clearcoatRoughness": 0.06, "metallic": 0.55, "roughness": 0.24},
        "Melbourne Red":       {"baseColor": [0.62, 0.04, 0.05, 1.0], "clearcoat": 1.0, "clearcoatRoughness": 0.06, "metallic": 0.45, "roughness": 0.24},
        "Imperial Blue":       {"baseColor": [0.03, 0.09, 0.24, 1.0], "clearcoat": 1.0, "clearcoatRoughness": 0.06, "metallic": 0.55, "roughness": 0.24},
        "Blue Ridge Mountain": {"baseColor": [0.16, 0.32, 0.36, 1.0], "clearcoat": 1.0, "clearcoatRoughness": 0.06, "metallic": 0.50, "roughness": 0.24},
        "Protonic Blue":       {"baseColor": [0.06, 0.28, 0.62, 1.0], "clearcoat": 1.0, "clearcoatRoughness": 0.06, "metallic": 0.45, "roughness": 0.24},
    },
}

def dump(obj, fn):
    with open(os.path.join(OUT, fn), 'w') as f: json.dump(obj, f, indent=2); f.write('\n')

dump(info, "info.json")
for key, title, desc, over, meta in CONFIGS:
    parts = dict(BASE)
    for slot, part in over.items():
        if part is None: parts.pop(slot, None)
        else: parts[slot] = part
    name = f"bmwi3_{key}"
    dump({"format": 2, "model": "bmwi3", "parts": parts}, f"{name}.pc")
    cfg_info = {"Configuration": f"{title}{DEV_TAG}", "Description": desc, "defaultPaintName1": PAINT}
    cfg_info.update(meta)
    dump(cfg_info, f"info_{name}.json")
    print(name, BUILD_ID)