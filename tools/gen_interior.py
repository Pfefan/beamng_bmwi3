#!/usr/bin/env python3
"""Generates bmwi3_interior.jbeam: dashboard, steering column/prop, driver camera, and front seats with occupant dummy slots."""
import sys, json
from bmwi3_structure import anchors, zone_nodes

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

INT_NODE_KG = 2.0
STRW_KG = 1.5
SEAT_NODE_KG = 1.0
SEAT_RIG_KG = 1.0

INT_NODES = {
    'dshr':     (-0.329, -0.550, 1.0814),
    'dsh':      ( 0.000, -0.550, 1.0814),
    'dshl':     ( 0.329, -0.550, 1.0814),
    'int_strw': ( 0.329, -0.367, 1.1564),
}

def seat_nodes_for(side):
    s = 1 if side == 'l' else -1
    return {
        f'sf1{side}':   (s * 0.14, -0.22, 0.56),
        f'sf1{side*2}': (s * 0.60, -0.22, 0.56),
        f'sf2{side}':   (s * 0.14,  0.22, 0.56),
        f'sf2{side*2}': (s * 0.60,  0.22, 0.56),
        f'sf3{side}':   (s * 0.18,  0.42, 1.24),
        f'sf3{side*2}': (s * 0.56,  0.42, 1.24),
        f'sf4{side}':   (s * 0.35,  0.68, 1.06),
    }

SEAT_FL = seat_nodes_for('l')
SEAT_FR = seat_nodes_for('r')

CAM_EYE = (0.329, 0.10, 1.49)
CAM_ANCHORS = anchors(CAM_EYE, count=6, pool=zone_nodes('cell', 'sill', 'side', 'green'))
CARRIER_MOUNTS = zone_nodes('cell', 'sill', 'side')
FLOOR_MOUNTS = zone_nodes('cell', 'sill')

def pos(p): return f"{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}"

def emit_seat(w, side, nodes_map, default_occupant):
    tag = 'FL' if side == 'l' else 'FR'
    s = 1 if side == 'l' else -1
    n1i, n1o = f'sf1{side}', f'sf1{side*2}'
    n2i, n2o = f'sf2{side}', f'sf2{side*2}'
    n3i, n3o = f'sf3{side}', f'sf3{side*2}'
    n4 = f'sf4{side}'
    # FL maps outer->FL and inner->FR; FR mirrors inner->FL and outer->FR so seat_occupant faces forward.
    att_fl, att_fr = (n1o, n1i) if side == 'l' else (n1i, n1o)
    att_rl, att_rr = (n2o, n2i) if side == 'l' else (n2i, n2o)
    att_tl, att_tr = (n3o, n3i) if side == 'l' else (n3i, n3o)

    w(f'"bmwi3_seat_{tag}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"BMW i3 {"Driver" if side == "l" else "Front Passenger"} Seat","value":400}},')
    w(f'    "slotType":"bmwi3_seat_{tag}",')
    w('    "slots2":[')
    w('        ["name","allowTypes","denyTypes","default","description"],')
    w(f'        ["seat_occupant_{tag}",["seat_occupant"],[],"{default_occupant}","Front {"Left" if side == "l" else "Right"} Seat Occupant",{{')
    if side == 'l':
        w('            "coreSlot":true,')
    w(f'            "nodeMove":{{"x":{s * 0.35:.3f},"y":0.08,"z":0.86}},')
    w('            "nodeRotate1":{"x":-12,"y":0,"z":0},')
    w('            "variables":{')
    w(f'                "$seatID":"{tag}",')
    if side == 'l':
        w('                "$isDriver":"LHD",')
    w(f'                "$seatName":"Front {"Left" if side == "l" else "Right"}",')
    w(f'                "$seatSide":"{"left" if side == "l" else "right"}",')
    w('                "$TriggerHighlightMesh":"seats",')
    w('                "$occupant_camPitch":12,')
    w('                "$occupantDragCoef":1,')
    w('                "$seatAttachmentStrength":150000,')
    w(f'                "$occupant_attachnodeFL":"{att_fl}",')
    w(f'                "$occupant_attachnodeFR":"{att_fr}",')
    w(f'                "$occupant_attachnodeRL":"{att_rl}",')
    w(f'                "$occupant_attachnodeRR":"{att_rr}",')
    w(f'                "$occupant_attachnodeTL":"{att_tl}",')
    w(f'                "$occupant_attachnodeTR":"{att_tr}",')
    w(f'                "$occupant_attachnodeRigifier":"{n4}"')
    w('            }')
    w('        }],')
    w('    ],')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"selfCollision":false},{"collision":false},{"nodeMaterial":"|NM_METAL"},{"frictionCoef":0.5},')
    w(f'        {{"group":"bmwi3_seat_{tag}"}},{{"nodeWeight":{SEAT_NODE_KG}}},')
    for n in (n1i, n1o, n2i, n2o, n3i, n3o):
        w(f'        ["{n}",{pos(nodes_map[n])}],')
    w(f'        {{"group":""}},{{"nodeWeight":{SEAT_RIG_KG}}},')
    w(f'        ["{n4}",{pos(nodes_map[n4])}],')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('        {"beamSpring":801000,"beamDamp":220,"beamDeform":15000,"beamStrength":"FLT_MAX"},')
    frame = (
        (n1i, n1o), (n2i, n2o), (n3i, n3o),
        (n1i, n2i), (n1o, n2o), (n1i, n2o), (n1o, n2i),
        (n2i, n3i), (n2o, n3o), (n2i, n3o), (n2o, n3i),
        (n1i, n3i), (n1o, n3o),
        (n4, n1i), (n4, n1o), (n4, n2i), (n4, n2o), (n4, n3i), (n4, n3o),
    )
    for a, b in frame:
        w(f'        ["{a}","{b}"],')
    w('        {"beamSpring":801000,"beamDamp":220,"beamDeform":20000,"beamStrength":"FLT_MAX"},')
    for n in (n1i, n1o, n2i, n2o):
        for k in anchors(nodes_map[n], count=4, pool=FLOOR_MOUNTS):
            w(f'        ["{n}","{k}"],')
    w('    ],')
    w('},')

L = []
w = L.append
w('{')
w('"bmwi3_interior": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 Interior (Dashboard, Steering Column, Seats)","value":500},')
w('    "slotType":"bmwi3_interior",')
w('    "slots":[')
w('        ["type","default","description"],')
w('        ["bmwi3_steer","bmwi3_steer","Steering Wheel"],')
w('        ["bmwi3_seat_FL","bmwi3_seat_FL","Driver Seat"],')
w('        ["bmwi3_seat_FR","bmwi3_seat_FR","Front Passenger Seat"],')
w('    ],')
w('    "slots2":[')
w('        ["name","allowTypes","denyTypes","default","description"],')
for side, tag, s in (('l', 'RL', 1), ('r', 'RR', -1)):
    fl, fr = (f'f4{side}', 'f4') if side == 'l' else ('f4', f'f4{side}')
    rl, rr = (f'f5{side}', 'f5') if side == 'l' else ('f5', f'f5{side}')
    tl, tr = (f'b5{side}', 'bh1') if side == 'l' else ('bh1', f'b5{side}')
    w(f'        ["seat_occupant_{tag}",["seat_occupant"],[],"occupant_generic","Rear {"Left" if side == "l" else "Right"} Seat Occupant",{{')
    w(f'            "nodeMove":{{"x":{s * 0.35:.3f},"y":0.85,"z":0.82}},')
    w('            "nodeRotate1":{"x":-12,"y":0,"z":0},')
    w('            "variables":{')
    w(f'                "$seatID":"{tag}",')
    w(f'                "$seatName":"Rear {"Left" if side == "l" else "Right"}",')
    w(f'                "$seatSide":"{"left" if side == "l" else "right"}",')
    w('                "$TriggerHighlightMesh":"seats",')
    w('                "$occupant_camPitch":12,')
    w('                "$occupantDragCoef":1,')
    w('                "$seatAttachmentStrength":150000,')
    w(f'                "$occupant_attachnodeFL":"{fl}",')
    w(f'                "$occupant_attachnodeFR":"{fr}",')
    w(f'                "$occupant_attachnodeRL":"{rl}",')
    w(f'                "$occupant_attachnodeRR":"{rr}",')
    w(f'                "$occupant_attachnodeTL":"{tl}",')
    w(f'                "$occupant_attachnodeTR":"{tr}",')
    w(f'                "$occupant_attachnodeRigifier":"bh1{side}"')
    w('            }')
    w('        }],')
w('    ],')
w('    "nodes":[')
w('        ["id","posX","posY","posZ"],')
w('        {"selfCollision":false},{"collision":false},{"nodeMaterial":"|NM_METAL"},{"frictionCoef":0.5},')
w(f'        {{"group":"bmwi3_dash"}},{{"nodeWeight":{INT_NODE_KG}}},')
for n in ('dshr', 'dsh', 'dshl'):
    w(f'        ["{n}",{pos(INT_NODES[n])}],')
w(f'        {{"group":"bmwi3_steering_column"}},{{"nodeWeight":{STRW_KG}}},')
w(f'        ["int_strw",{pos(INT_NODES["int_strw"])}],')
w('        {"group":""},')
w('    ],')
w('    "beams":[')
w('        ["id1:","id2:"],')
w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
w('        {"beamSpring":450100,"beamDamp":160,"beamDeform":20000,"beamStrength":100000},')
w('        ["dshr","dsh"],')
w('        ["dsh","dshl"],')
w('        ["dshr","dshl"],')
for n in ('dshr', 'dsh', 'dshl', 'int_strw'):
    for k_name in anchors(INT_NODES[n], count=6, pool=CARRIER_MOUNTS):
        w(f'        ["{n}","{k_name}"],')
w('    ],')
w('    "camerasInternal":[')
w('        ["type", "x", "y", "z", "fov", "id1:", "id2:", "id3:", "id4:", "id5:", "id6:"],')
w('        {"nodeWeight":1.9},')
w('        {"selfCollision":false},')
w('        {"collision":false},')
w('        {"beamSpring":55000,"beamDamp":250},')
ids = ",".join(f'"{n}"' for n in CAM_ANCHORS)
w(f'        ["driver", {CAM_EYE[0]}, {CAM_EYE[1]}, {CAM_EYE[2]}, 65, {ids}, {{"isInside":true,"beamDeform":5001000,"beamStrength":"FLT_MAX"}}],')
w('    ],')
w('    "torsionbars":[')
w('        ["id1:","id2:","id3:","id4:"],')
w('        {"spring":20000,"damp":1,"deform":18000,"strength":28000},')
w('        ["int_strw","dshl","dsh","f1l"],')
w('    ],')
w('    "controller":[')
w('        ["fileName"],')
w('        ["gauges/genericGauges",{"name":"gauges"}],')
w('        ["gauges/customModules/environmentData"],')
w('        ["gauges/customModules/electricMotorData"],')
w('    ],')
w('    "gauges":{')
w('        "configuration":{')
w('            "materialName":"@bmwi3_screens",')
w('            "htmlPath":"local://local/vehicles/bmwi3/gauges_screen/bmwi3_screens.html",')
w('            "displayWidth":1440,')
w('            "displayHeight":320,')
w('        },')
w('        "displayData":{')
w('            "electrics":["signal_L","signal_R","lights","highbeam","parkingbrake","absActive","hasABS","esc","escActive","tcs","tcsActive","gear","fuel","wheelspeed","odometer","trip","ignitionLevel","lowfuel","bmwi3_ecoMode"],')
w('            "powertrain":[["deviceName","property"],["rearMotor","outputTorque1"],["rearMotor","outputAV1"]],')
w('            "customModules":[["moduleName","property"],["electricMotorData","currentPower"],["electricMotorData","remainingRange"],["environmentData","temperatureEnv"],["environmentData","time"]],')
w('        },')
w('    },')
w('},')
w('"bmwi3_steer": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 Steering Wheel","value":100},')
w('    "slotType":"bmwi3_steer",')
w('    "props":[')
w('        ["func","mesh","idRef:","idX:","idY:","baseRotation","rotation","translation","min","max","offset","multiplier"],')
w('        ["steering","bmwi3_steering","int_strw","dshl","dsh",{"x":0,"y":90,"z":180},{"x":0,"y":0,"z":1},{"x":0,"y":0,"z":0},-1000,1000,0,1,{"ignoreNodeOffset":true,"baseTranslationGlobalRigid":{"x":0.33994,"y":-0.312965,"z":1.225158}}],')
w('    ],')
w('},')
emit_seat(w, 'l', SEAT_FL, 'occupant_generic')
emit_seat(w, 'r', SEAT_FR, 'occupant_generic')
w('}')
open(f"{OUT}/bmwi3_interior.jbeam", 'w').write("\n".join(L) + "\n")

bud_path = f"{OUT}/mass_budget.json"
bud = json.load(open(bud_path))
extra = bud.setdefault('extra', {})
all_nodes = [(INT_NODES[n], INT_NODE_KG if n != 'int_strw' else STRW_KG) for n in INT_NODES]
for seat in (SEAT_FL, SEAT_FR):
    for n, p in seat.items():
        all_nodes.append((p, SEAT_RIG_KG if n.startswith('sf4') else SEAT_NODE_KG))
int_mass = sum(wt for _, wt in all_nodes)
int_y_mom = sum(p[1] * wt for p, wt in all_nodes)
int_z_mom = sum(p[2] * wt for p, wt in all_nodes)
extra['interior'] = dict(mass=int_mass, y_moment=int_y_mom, z_moment=int_z_mom)
json.dump(bud, open(bud_path, 'w'), indent=1)
print(f"interior: {len(all_nodes)} nodes ({int_mass:.1f} kg), 2 front seat frames with occupant dummy slots")
