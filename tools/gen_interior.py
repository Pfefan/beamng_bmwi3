#!/usr/bin/env python3
"""Generates bmwi3_interior.jbeam: dashboard carrier, steering column, driver camera, and steering wheel prop."""
import sys, json
from bmwi3_structure import anchors, zone_nodes

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

INT_NODE_KG = 2.0
STRW_KG = 1.5

INT_NODES = {
    'dshr':     (-0.329, -0.550, 1.0814),
    'dsh':      ( 0.000, -0.550, 1.0814),
    'dshl':     ( 0.329, -0.550, 1.0814),
    'int_strw': ( 0.329, -0.367, 1.1564),
}

CAM_EYE = (0.329, 0.10, 1.42)
CAM_ANCHORS = anchors(CAM_EYE, count=6, pool=zone_nodes('cell', 'sill', 'side', 'green'))
CARRIER_MOUNTS = zone_nodes('cell', 'sill', 'side')

def pos(p): return f"{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}"

L = []
w = L.append
w('{')
w('"bmwi3_interior": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 interior (dashboard + steering column)","value":500},')
w('    "slotType":"bmwi3_interior",')
w('    "slots":[')
w('        ["type","default","description"],')
w('        ["bmwi3_steer","bmwi3_steer","Steering Wheel"],')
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
w('        {"beamSpring":500100,"beamDamp":50,"beamDeform":20000,"beamStrength":100000},')
w('        ["dshr","dsh"],')
w('        ["dsh","dshl"],')
w('        ["dshr","dshl"],')
for n in ('dshr', 'dsh', 'dshl', 'int_strw'):
    for k_name in anchors(INT_NODES[n], count=4, pool=CARRIER_MOUNTS):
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
w('},')
w('"bmwi3_steer": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 steering wheel","value":100},')
w('    "slotType":"bmwi3_steer",')
w('    "props":[')
w('        ["func","mesh","idRef:","idX:","idY:","baseRotation","rotation","translation","min","max","offset","multiplier"],')
# Offset 180 rolls the exported steering wheel right-side up around the column without inverting steering direction.
w('        ["steering","i3_steer","int_strw","dshl","dsh",{"x":0,"y":90,"z":180},{"x":0,"y":0,"z":1},{"x":0,"y":0,"z":0},-1000,1000,180,1,{"baseTranslation":{"x":0,"y":0,"z":0}}],')
w('    ],')
w('},')
w('}')
open(f"{OUT}/bmwi3_interior.jbeam", 'w').write("\n".join(L) + "\n")

bud_path = f"{OUT}/mass_budget.json"
bud = json.load(open(bud_path))
extra = bud.setdefault('extra', {})
int_mass = 3 * INT_NODE_KG + STRW_KG
int_y_mom = sum(INT_NODES[n][1] * (INT_NODE_KG if n != 'int_strw' else STRW_KG) for n in INT_NODES)
int_z_mom = sum(INT_NODES[n][2] * (INT_NODE_KG if n != 'int_strw' else STRW_KG) for n in INT_NODES)
extra['interior'] = dict(mass=int_mass, y_moment=int_y_mom, z_moment=int_z_mom)
json.dump(bud, open(bud_path, 'w'), indent=1)
print(f"interior: 4 nodes ({int_mass:.1f} kg), 1 torsionbar, 1 prop")
