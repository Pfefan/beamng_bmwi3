#!/usr/bin/env python3
"""Generates bmwi3_body.jbeam: flexbodies, wheel styles, interior worlds, wood trims, and lighting."""
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

EXTERIOR_MESHES = [
    ("bmwi3_body", ["bmwi3_chassis"]),
    ("bmwi3_bumper_front", ["bmwi3_chassis"]),
    ("bmwi3_fender_FL", ["bmwi3_chassis"]),
    ("bmwi3_fender_FR", ["bmwi3_chassis"]),
    ("bmwi3_rocker_L", ["bmwi3_chassis"]),
    ("bmwi3_rocker_R", ["bmwi3_chassis"]),
    ("bmwi3_roof", ["bmwi3_chassis"]),
    ("bmwi3_underbody", ["bmwi3_chassis", "bmwi3_battery"]),
    ("bmwi3_glass", ["bmwi3_chassis"]),
    ("bmwi3_windscreen", ["bmwi3_chassis"]),
    ("bmwi3_lights_F_L", ["bmwi3_chassis"]),
    ("bmwi3_lights_F_R", ["bmwi3_chassis"]),
    ("bmwi3_lights_R_L", ["bmwi3_chassis"]),
    ("bmwi3_lights_R_R", ["bmwi3_chassis"]),
    ("bmwi3_frunk", ["bmwi3_chassis"]),
    ("bmwi3_plate_mount_R", ["bmwi3_chassis"]),
    ("bmwi3_cargo_floor", ["bmwi3_chassis"]),
    ("bmwi3_cargo_cover", ["bmwi3_chassis"]),
    ("bmwi3_caliper_FL", ["bmwi3_hub_F"]),
    ("bmwi3_caliper_FR", ["bmwi3_hub_F"]),
    ("bmwi3_caliper_RL", ["bmwi3_hub_R"]),
    ("bmwi3_caliper_RR", ["bmwi3_hub_R"]),
]

INTERIOR_MESHES = [
    ("bmwi3_interior", ["bmwi3_chassis", "bmwi3_dash", "bmwi3_steering_column"]),
    ("bmwi3_cockpit", ["bmwi3_dash", "bmwi3_chassis"]),
    ("bmwi3_display", ["bmwi3_dash", "bmwi3_chassis"]),
    ("bmwi3_console_controls", ["bmwi3_dash", "bmwi3_chassis"]),
    ("bmwi3_seat_FL", ["bmwi3_chassis"]),
    ("bmwi3_seat_FR", ["bmwi3_chassis"]),
    ("bmwi3_seats_R", ["bmwi3_chassis"]),
    ("bmwi3_seat_rails", ["bmwi3_chassis"]),
    ("bmwi3_seat_slider_FL", ["bmwi3_chassis"]),
    ("bmwi3_seat_slider_FR", ["bmwi3_chassis"]),
    ("bmwi3_rear_seat_carrier", ["bmwi3_chassis"]),
]

WHEEL_STYLES = [
    ("430", "BMW i3 20-inch Style 430 Double-Spoke"),
    ("428", "BMW i3 19-inch Style 428 Turbine"),
]

INTERIOR_WORLDS = [
    ("bmwi3_world_giga", "i3_giga", "Giga World (Light Wool & Natural Leather)", 1800),
    ("bmwi3_world_mega", "i3_mega", "Mega World (Carum Spice Grey Loft)", 1400),
    ("bmwi3_world_deka", "i3_deka", "Deka World (Dark Charcoal Cloth)", 0),
    ("bmwi3_world_tera", "i3_tera", "Tera World (Dalbergia Brown Leather)", 2600),
]

WOOD_TRIMS = [
    ("bmwi3_wood_eucalyptus", "eucalyptus", "Light Eucalyptus Wood", 400),
    ("bmwi3_wood_oak", "oak", "Dark Oak Wood", 400),
    ("bmwi3_wood_grained", "grained", "Grained Charcoal (Deka / Mega)", 0),
]

L = []
w = L.append
w('{')
w('"bmwi3_body": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 Body","value":2000},')
w('    "slotType":"bmwi3_body",')
w('    "slots":[')
w('        ["type","default","description"],')
w('        ["bmwi3_wheel_visual","bmwi3_wheels_430","Wheel Visual Style"],')
w('    ],')
w('    "glowMap":{')
w('        "bmwi3_v8_drl_L":{"simpleFunction":{"ignitionLevel":0.5},"off":"bmwi3_v8_drl_L","on":"bmwi3_v8_drl_L_on"},')
w('        "bmwi3_v8_drl_R":{"simpleFunction":{"ignitionLevel":0.5},"off":"bmwi3_v8_drl_R","on":"bmwi3_v8_drl_R_on"},')
w('        "bmwi3_v8_low":{"simpleFunction":{"lowbeam":0.49,"highbeam":0.49},"off":"bmwi3_v8_low","on":"bmwi3_v8_low_on"},')
w('        "bmwi3_v8_high":{"simpleFunction":{"highbeam":0.49},"off":"bmwi3_v8_high","on":"bmwi3_v8_high_on"},')
w('        "bmwi3_v8_tail":{"simpleFunction":{"lowhighbeam":0.49,"running":0.49},"off":"bmwi3_v8_tail","on":"bmwi3_v8_tail_on"},')
w('        "bmwi3_v8_stop":{"simpleFunction":{"brakelights":0.49},"off":"bmwi3_v8_stop","on":"bmwi3_v8_stop_on"},')
w('        "bmwi3_v8_turn_L":{"simpleFunction":{"signal_L":0.49},"off":"bmwi3_v8_turn_L","on":"bmwi3_v8_turn_L_on"},')
w('        "bmwi3_v8_turn_R":{"simpleFunction":{"signal_R":0.49},"off":"bmwi3_v8_turn_R","on":"bmwi3_v8_turn_R_on"},')
w('        "bmwi3_v8_reverse":{"simpleFunction":{"reverse":0.49},"off":"bmwi3_v8_reverse","on":"bmwi3_v8_reverse_on"},')
w('        "bmwi3_v8_fog":{"simpleFunction":{"fog":0.49},"off":"bmwi3_v8_fog","on":"bmwi3_v8_fog_on"},')
w('    },')
w('    "props":[')
w('        ["func","mesh","idRef:","idX:","idY:","baseRotation","rotation","translation","min","max","offset","multiplier"],')
w('        ["lowbeam","SPOTLIGHT","fb2","fb2l","fb3",{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},0,0,0,1,{"baseTranslationGlobal":{"x":0.529,"y":-1.845,"z":0.986},"baseRotationGlobal":{"x":-1.2,"y":0,"z":180},"lightRange":145,"lightInnerAngle":105,"lightOuterAngle":110,"lightIntensityCd":24000,"lightColor":{"r":245,"g":244,"b":255,"a":255},"lightCastShadows":true,"flareName":"vehicleHeadLightFlare","flareScale":0.05,"cookieName":"art/special/BNG_light_cookie_projector_lhd_eu.color.png"}],')
w('        ["lowbeam","SPOTLIGHT","fb2","fb2l","fb3",{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},0,0,0,1,{"baseTranslationGlobal":{"x":-0.529,"y":-1.845,"z":0.986},"baseRotationGlobal":{"x":-1.2,"y":0,"z":180},"lightRange":145,"lightInnerAngle":105,"lightOuterAngle":110,"lightIntensityCd":24000,"lightColor":{"r":245,"g":244,"b":255,"a":255},"lightCastShadows":true,"flareName":"vehicleHeadLightFlare","flareScale":0.05,"cookieName":"art/special/BNG_light_cookie_projector_lhd_eu.color.png"}],')
w('        ["highbeam","SPOTLIGHT","fb2","fb2l","fb3",{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},0,0,0,1,{"baseTranslationGlobal":{"x":0.529,"y":-1.845,"z":0.986},"baseRotationGlobal":{"x":0,"y":0,"z":180},"lightRange":210,"lightInnerAngle":105,"lightOuterAngle":110,"lightIntensityCd":85000,"lightColor":{"r":248,"g":246,"b":255,"a":255},"lightCastShadows":true,"flareName":"vehicleHeadLightFlare","flareScale":0.07,"cookieName":"art/special/BNG_light_cookie_high.color.png"}],')
w('        ["highbeam","SPOTLIGHT","fb2","fb2l","fb3",{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},0,0,0,1,{"baseTranslationGlobal":{"x":-0.529,"y":-1.845,"z":0.986},"baseRotationGlobal":{"x":0,"y":0,"z":180},"lightRange":210,"lightInnerAngle":105,"lightOuterAngle":110,"lightIntensityCd":85000,"lightColor":{"r":248,"g":246,"b":255,"a":255},"lightCastShadows":true,"flareName":"vehicleHeadLightFlare","flareScale":0.07,"cookieName":"art/special/BNG_light_cookie_high.color.png"}],')
w('    ],')
w('    "flexbodies":[')
w('        ["mesh", "[group]:"],')
for mesh, grps in EXTERIOR_MESHES:
    gstr = ",".join(f'"{g}"' for g in grps)
    w(f'        ["{mesh}", [{gstr}]],')
w('    ],')
w('},')

for code, label in WHEEL_STYLES:
    w(f'"bmwi3_wheels_{code}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"{label}","value":1200}},')
    w('    "slotType":"bmwi3_wheel_visual",')
    w('    "flexbodies":[')
    w('        ["mesh", "[group]:"],')
    for pos in ('FL', 'FR', 'RL', 'RR'):
        w(f'        ["bmwi3_rim{code}_{pos}", ["wheel_{pos}"]],')
    for pos in ('FL', 'FR', 'RL', 'RR'):
        w(f'        ["bmwi3_tire{code}_{pos}", ["wheel_{pos}","tire_{pos}"]],')
    w('    ],')
    w('},')

w('"bmwi3_interior_mesh": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 Interior","value":500},')
w('    "slotType":"bmwi3_interior_mesh",')
w('    "slots":[')
w('        ["type","default","description"],')
w('        ["skin_interior","bmwi3_world_giga","Interior World"],')
w('        ["skin_bmwi3_wood","bmwi3_wood_eucalyptus","Dashboard Trim"],')
w('    ],')
w('    "flexbodies":[')
w('        ["mesh", "[group]:"],')
for mesh, grps in INTERIOR_MESHES:
    gstr = ",".join(f'"{g}"' for g in grps)
    w(f'        ["{mesh}", [{gstr}]],')
w('    ],')
w('},')

for pn, skin, label, val in INTERIOR_WORLDS:
    w(f'"{pn}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"{label}","value":{val}}},')
    w('    "slotType":"skin_interior",')
    w(f'    "skinName":"{skin}",')
    w('},')

for pn, skin, label, val in WOOD_TRIMS:
    w(f'"{pn}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"{label}","value":{val}}},')
    w('    "slotType":"skin_bmwi3_wood",')
    w(f'    "skinName":"{skin}",')
    w('},')

w('}')

open(f"{OUT}/bmwi3_body.jbeam", 'w').write("\n".join(L) + "\n")
print(f"Generated bmwi3_body.jbeam: {len(EXTERIOR_MESHES)} exterior + {len(WHEEL_STYLES)} wheel styles + {len(INTERIOR_WORLDS)} interior worlds.")
