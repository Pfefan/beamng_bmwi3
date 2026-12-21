#!/usr/bin/env python3
"""Generates bmwi3_body.jbeam: flexbodies, wheel styles, interior worlds, wood trims, and lighting."""
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

EXTERIOR_MESHES = [
    ("bmwi3_body", ["bmwi3_chassis"], None),
    ("bmwi3_rocker_L", ["bmwi3_chassis"], None),
    ("bmwi3_rocker_R", ["bmwi3_chassis"], None),
    ("bmwi3_roof", ["bmwi3_chassis"], None),
    ("bmwi3_underbody", ["bmwi3_chassis", "bmwi3_battery"], None),
    ("bmwi3_windscreen", ["bmwi3_chassis"], None),
    ("bmwi3_windscreen_glass", ["bmwi3_chassis"], {"deformGroup": "windshield_break", "deformMaterialBase": "bmwi3_glass_ws", "deformMaterialDamaged": "bmwi3_windscreen_dmg"}),
    ("bmwi3_glass_HL_L", ["bmwi3_chassis"], {"deformGroup": "headlight_L_break", "deformMaterialBase": "bmwi3_lamp_cover_FL", "deformMaterialDamaged": "bmwi3_lamp_dmg"}),
    ("bmwi3_glass_HL_R", ["bmwi3_chassis"], {"deformGroup": "headlight_R_break", "deformMaterialBase": "bmwi3_lamp_cover_FR", "deformMaterialDamaged": "bmwi3_lamp_dmg"}),
    ("bmwi3_trim_Q", ["bmwi3_chassis"], None),
    ("bmwi3_glass_Q_L", ["bmwi3_chassis"], {"deformGroup": "quarterglass_L_break", "deformMaterialBase": "bmwi3_glass_QL", "deformMaterialDamaged": "bmwi3_glass_dmg"}),
    ("bmwi3_glass_Q_R", ["bmwi3_chassis"], {"deformGroup": "quarterglass_R_break", "deformMaterialBase": "bmwi3_glass_QR", "deformMaterialDamaged": "bmwi3_glass_dmg"}),
    ("bmwi3_glass_RL_L", ["bmwi3_chassis"], {"deformGroup": "rearlight_L_break", "deformMaterialBase": "bmwi3_lamp_cover_BL", "deformMaterialDamaged": "bmwi3_lamp_dmg"}),
    ("bmwi3_glass_RL_R", ["bmwi3_chassis"], {"deformGroup": "rearlight_R_break", "deformMaterialBase": "bmwi3_lamp_cover_BR", "deformMaterialDamaged": "bmwi3_lamp_dmg"}),
    ("bmwi3_lights_F_L", ["bmwi3_chassis"], None),
    ("bmwi3_lights_F_R", ["bmwi3_chassis"], None),
    ("bmwi3_lights_R_L", ["bmwi3_chassis"], None),
    ("bmwi3_lights_R_R", ["bmwi3_chassis"], None),
    ("bmwi3_frunk", ["bmwi3_chassis"], None),
    ("bmwi3_plate_mount_R", ["bmwi3_chassis"], None),
    ("bmwi3_cargo_floor", ["bmwi3_chassis"], None),
    ("bmwi3_cargo_cover", ["bmwi3_chassis"], None),
    ("bmwi3_caliper_FL", ["bmwi3_hub_F"], None),
    ("bmwi3_caliper_FR", ["bmwi3_hub_F"], None),
    ("bmwi3_caliper_RL", ["bmwi3_hub_R"], None),
    ("bmwi3_caliper_RR", ["bmwi3_hub_R"], None),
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
    ("431",  "431", "BMW i3 20-inch Style 431 Double-Spoke Bi-Color (175/195 Wide)"),
    ("431b", "431", "BMW i3 20-inch Style 431 Double-Spoke Jet Black (175/195 Wide)"),
    ("428",  "428", "BMW i3 19-inch Style 428 Turbine Bi-Color (155/175)"),
    ("427",  "427", "BMW i3 19-inch Style 427 Star-Spoke (155 Square / Winter)"),
    ("429",  "429", "BMW i3 19-inch Style 429 Turbine (155/175)"),
    ("430",  "430", "BMW i3 20-inch Style 430 Double-Spoke (155/175)"),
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
w('    "glowMap":{')
w('        "bmwi3_v8_drl_L":{"simpleFunction":{"ignitionLevel":0.5},"off":"bmwi3_v8_drl_L","on":"bmwi3_v8_drl_L_on","deformGroup":"headlight_L_break"},')
w('        "bmwi3_v8_drl_R":{"simpleFunction":{"ignitionLevel":0.5},"off":"bmwi3_v8_drl_R","on":"bmwi3_v8_drl_R_on","deformGroup":"headlight_R_break"},')
w('        "bmwi3_v8_low_L":{"simpleFunction":{"lowbeam":0.49,"highbeam":0.49},"off":"bmwi3_v8_low_L","on":"bmwi3_v8_low_L_on","deformGroup":"headlight_L_break"},')
w('        "bmwi3_v8_low_R":{"simpleFunction":{"lowbeam":0.49,"highbeam":0.49},"off":"bmwi3_v8_low_R","on":"bmwi3_v8_low_R_on","deformGroup":"headlight_R_break"},')
w('        "bmwi3_v8_high_L":{"simpleFunction":{"highbeam":0.49},"off":"bmwi3_v8_high_L","on":"bmwi3_v8_high_L_on","deformGroup":"headlight_L_break"},')
w('        "bmwi3_v8_high_R":{"simpleFunction":{"highbeam":0.49},"off":"bmwi3_v8_high_R","on":"bmwi3_v8_high_R_on","deformGroup":"headlight_R_break"},')
w('        "bmwi3_v8_turn_L":{"simpleFunction":{"signal_L":0.49},"off":"bmwi3_v8_turn_L","on":"bmwi3_v8_turn_L_on","deformGroup":"headlight_L_break"},')
w('        "bmwi3_v8_turn_R":{"simpleFunction":{"signal_R":0.49},"off":"bmwi3_v8_turn_R","on":"bmwi3_v8_turn_R_on","deformGroup":"headlight_R_break"},')
w('        "bmwi3_v8_mturn_L":{"simpleFunction":{"signal_L":0.49},"off":"bmwi3_v8_mturn_L","on":"bmwi3_v8_mturn_L_on","deformGroup":"mirror_L_break"},')
w('        "bmwi3_v8_mturn_R":{"simpleFunction":{"signal_R":0.49},"off":"bmwi3_v8_mturn_R","on":"bmwi3_v8_mturn_R_on","deformGroup":"mirror_R_break"},')
w('        "bmwi3_v8_tail_L":{"simpleFunction":{"lowhighbeam":0.49,"running":0.49},"off":"bmwi3_v8_tail_L","on":"bmwi3_v8_tail_L_on","deformGroup":"taillight_L_break"},')
w('        "bmwi3_v8_tail_R":{"simpleFunction":{"lowhighbeam":0.49,"running":0.49},"off":"bmwi3_v8_tail_R","on":"bmwi3_v8_tail_R_on","deformGroup":"taillight_R_break"},')
w('        "bmwi3_v8_stop_L":{"simpleFunction":{"brakelights":0.49},"off":"bmwi3_v8_stop_L","on":"bmwi3_v8_stop_L_on","deformGroup":"taillight_L_break"},')
w('        "bmwi3_v8_stop_R":{"simpleFunction":{"brakelights":0.49},"off":"bmwi3_v8_stop_R","on":"bmwi3_v8_stop_R_on","deformGroup":"taillight_R_break"},')
w('        "bmwi3_v8_stop_C":{"simpleFunction":{"brakelights":0.49},"off":"bmwi3_v8_stop_C","on":"bmwi3_v8_stop_C_on","deformGroup":"chmsl_break"},')
w('        "bmwi3_v8_rturn_L":{"simpleFunction":{"signal_L":0.49},"off":"bmwi3_v8_rturn_L","on":"bmwi3_v8_rturn_L_on","deformGroup":"taillight_L_break"},')
w('        "bmwi3_v8_rturn_R":{"simpleFunction":{"signal_R":0.49},"off":"bmwi3_v8_rturn_R","on":"bmwi3_v8_rturn_R_on","deformGroup":"taillight_R_break"},')
w('        "bmwi3_v8_reverse_L":{"simpleFunction":{"reverse":0.49},"off":"bmwi3_v8_reverse_L","on":"bmwi3_v8_reverse_L_on","deformGroup":"rearlight_L_break"},')
w('        "bmwi3_v8_reverse_R":{"simpleFunction":{"reverse":0.49},"off":"bmwi3_v8_reverse_R","on":"bmwi3_v8_reverse_R_on","deformGroup":"rearlight_R_break"},')
w('        "bmwi3_v8_fog_L":{"simpleFunction":{"fog":0.49},"off":"bmwi3_v8_fog_L","on":"bmwi3_v8_fog_L_on","deformGroup":"rearlight_L_break"},')
w('        "bmwi3_v8_fog_R":{"simpleFunction":{"fog":0.49},"off":"bmwi3_v8_fog_R","on":"bmwi3_v8_fog_R_on","deformGroup":"rearlight_R_break"},')
w('    },')
w('    "props":[')
w('        ["func","mesh","idRef:","idX:","idY:","baseRotation","rotation","translation","min","max","offset","multiplier"],')
w('        ["lowbeam","SPOTLIGHT","fb2","fb2l","fb3",{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},0,0,0,1,{"deformGroup":"headlight_L_break","baseTranslationGlobal":{"x":0.529,"y":-1.845,"z":0.986},"baseRotationGlobal":{"x":-1.2,"y":0,"z":180},"lightRange":145,"lightInnerAngle":105,"lightOuterAngle":110,"lightIntensityCd":24000,"lightColor":{"r":245,"g":244,"b":255,"a":255},"lightCastShadows":true,"flareName":"vehicleHeadLightFlare","flareScale":0.05,"cookieName":"art/special/BNG_light_cookie_projector_lhd_eu.color.png"}],')
w('        ["lowbeam","SPOTLIGHT","fb2","fb2l","fb3",{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},0,0,0,1,{"deformGroup":"headlight_R_break","baseTranslationGlobal":{"x":-0.529,"y":-1.845,"z":0.986},"baseRotationGlobal":{"x":-1.2,"y":0,"z":180},"lightRange":145,"lightInnerAngle":105,"lightOuterAngle":110,"lightIntensityCd":24000,"lightColor":{"r":245,"g":244,"b":255,"a":255},"lightCastShadows":true,"flareName":"vehicleHeadLightFlare","flareScale":0.05,"cookieName":"art/special/BNG_light_cookie_projector_lhd_eu.color.png"}],')
w('        ["highbeam","SPOTLIGHT","fb2","fb2l","fb3",{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},0,0,0,1,{"deformGroup":"headlight_L_break","baseTranslationGlobal":{"x":0.529,"y":-1.845,"z":0.986},"baseRotationGlobal":{"x":0,"y":0,"z":180},"lightRange":210,"lightInnerAngle":105,"lightOuterAngle":110,"lightIntensityCd":85000,"lightColor":{"r":248,"g":246,"b":255,"a":255},"lightCastShadows":true,"flareName":"vehicleHeadLightFlare","flareScale":0.07,"cookieName":"art/special/BNG_light_cookie_high.color.png"}],')
w('        ["highbeam","SPOTLIGHT","fb2","fb2l","fb3",{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},{"x":0,"y":0,"z":0},0,0,0,1,{"deformGroup":"headlight_R_break","baseTranslationGlobal":{"x":-0.529,"y":-1.845,"z":0.986},"baseRotationGlobal":{"x":0,"y":0,"z":180},"lightRange":210,"lightInnerAngle":105,"lightOuterAngle":110,"lightIntensityCd":85000,"lightColor":{"r":248,"g":246,"b":255,"a":255},"lightCastShadows":true,"flareName":"vehicleHeadLightFlare","flareScale":0.07,"cookieName":"art/special/BNG_light_cookie_high.color.png"}],')
w('    ],')
w('    "flexbodies":[')
w('        ["mesh", "[group]:", "nonFlexMaterials"],')
for mesh, grps, opts in EXTERIOR_MESHES:
    gstr = ",".join(f'"{g}"' for g in grps)
    if opts:
        ostr = ",".join(f'"{k}":"{v}"' for k, v in opts.items())
        w(f'        {{{ostr}}},')
        w(f'        ["{mesh}", [{gstr}], []],')
        w('        {"deformGroup":""},')
    else:
        w(f'        ["{mesh}", [{gstr}]],')
w('    ],')
w('},')

for code, tire_code, label in WHEEL_STYLES:
    for axle, pair in (('F', ('FL', 'FR')), ('R', ('RL', 'RR'))):
        w(f'"bmwi3_wheels_{code}_{axle}": {{')
        w(f'    "information":{{"authors":"bmwi3 project","name":"{label}","value":600}},')
        w(f'    "slotType":"bmwi3_wheel_visual_{axle}",')
        w('    "flexbodies":[')
        w('        ["mesh", "[group]:"],')
        for pos in pair:
            w(f'        ["bmwi3_rim{code}_{pos}", ["wheel_{pos}"]],')
        for pos in pair:
            w(f'        ["bmwi3_tire{tire_code}_{pos}", ["wheel_{pos}","tire_{pos}"]],')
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
