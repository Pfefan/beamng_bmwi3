#!/usr/bin/env python3
"""Generates bmwi3_interior.jbeam: dashboard nodes + steering column torsionbar + steering wheel prop slot.
Pattern from eSBR sbr_interior.jbeam (lines 9-24 slots, 97-127 nodes/torsionbars/torsionHydros)
and sbr_steeringwheels.jbeam (lines 1-14 props-only steering wheel part).

Session 12 (Phase A #2): adds the steering column structure so a steering wheel mesh can be dropped in
later (Phase B body import). Without a mesh, the steering wheel prop is invisible but the structural
nodes + torsionbar + prop slot are all in place.

Run after gen_suspension.py (writes mass_budget.json) and before/with gen_chassis.py.
Adds its masses to mass_budget.json 'extra' section so the chassis solver accounts for them."""
import sys, json, math
import numpy as np
from bmwi3_params import *
from bmwi3_structure import anchors, zone_nodes
OUT = sys.argv[1] if len(sys.argv) > 1 else "."

# Dashboard + steering column nodes (vehicle frame: +X left, +Y back, +Z up, forward = -Y)
# Per eSBR pattern: dashboard anchor nodes near the front seats (Y ~ -0.5 to -0.6, Z ~ 0.7)
# Steering wheel pivot int_strw at Y = -0.475, X = +0.372 (left-hand drive; for RHD mirror X).
# Node weights: dashboard anchor nodes 2 kg each (real dash structure ~5-10 kg; 6 kg for 3 nodes is reasonable),
# steering column pivot 1.5 kg (heavier so FFB doesn't accelerate it too much and to keep integrator stable with the
# 1.5 MN/m dash triangulation beams: 2 kg nodes -> mu = 1.0 -> dt*sqrt(k/mu) = 0.61, under 1.0).
INT_NODE_KG = 2.0     # dashboard anchor nodes (heavier for integrator stability with stiff dash beams)
STRW_KG = 1.5         # steering wheel pivot node (FFB + integrator stability)

# Interior node coordinates (Pattern: eSBR sbr_interior.jbeam lines 107-115)
# Dashboard: 3 anchor nodes across the dash (right, center, left), just behind the front axle.
# Steering column pivot: int_strw, in front of the driver (left-hand drive default).
# Steering column anchor (int_strw) attached to dashboard via a torsionbar that rigidifies the column.
INT_NODES = {
    'dshr':    (-0.329, -0.550, 1.0814),  # dashboard right anchor
    'dsh':     ( 0.000, -0.550, 1.0814),  # dashboard center anchor
    'dshl':    ( 0.329, -0.550, 1.0814),  # dashboard left anchor (driver side for LHD)
    'int_strw':( 0.329, -0.367, 1.1564),  # steering wheel pivot (true FBX hub position + DZ)
}

# Driver camera: eye position behind the wheel, held by 6 roof/pillar body nodes.
CAM_EYE = (0.329, 0.10, 1.42)
CAM_ANCHORS = anchors(CAM_EYE, count=6, pool=zone_nodes('cell', 'sill', 'side', 'green'))

def pos(p): return f"{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}"
L = []; w = L.append
w('{')
# ---------------- bmwi3_interior (dashboard + steering column structure)
w('"bmwi3_interior": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 interior (dashboard + steering column, DRAFT, no flexbody yet)","value":500},')
w('    "slotType":"bmwi3_interior",')
w('    // Session 12 (Phase A #2): pattern from eSBR sbr_interior.jbeam lines 9-127.')
w('    // Provides dashboard anchor nodes + steering column torsionbar + slot for the steering wheel prop.')
w('    // NO FLEXBODY YET: when the BMW i3 body FBX is imported (Phase B), bind the dash mesh here.')
w('    "slots":[')
w('        ["type","default","description"],')
w('        ["bmwi3_steer","bmwi3_steer","Steering Wheel"],')
w('    ],')
w('    "nodes":[')
w('        ["id","posX","posY","posZ"],')
w('        {"selfCollision":false},{"collision":false},{"nodeMaterial":"|NM_METAL"},{"frictionCoef":0.5},')
w(f'        {{"group":"bmwi3_dash"}},{{"nodeWeight":{INT_NODE_KG}}},')
for n in ('dshr','dsh','dshl'):
    w(f'        ["{n}",{pos(INT_NODES[n])}],')
w(f'        {{"group":"bmwi3_steering_column"}},{{"nodeWeight":{STRW_KG}}},')
w(f'        ["int_strw",{pos(INT_NODES["int_strw"])}],')
w('        {"group":""},')
w('    ],')
w('    "beams":[')
w('        ["id1:","id2:"],')
w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
w('        {"beamSpring":500100,"beamDamp":50,"beamDeform":20000,"beamStrength":100000},')
# dashboard triangulation (3 nodes -> 3 beams)
w('        ["dshr","dsh"],')
w('        ["dsh","dshl"],')
w('        ["dshr","dshl"],')
# the instrument-panel carrier hangs between the A-pillars, the cowl and the floor
CARRIER_MOUNTS = zone_nodes('cell', 'sill', 'side')
for n in ('dshr','dsh','dshl','int_strw'):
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
# Steering column rigidification: torsionbar between int_strw and dshl, axis through dshl-dsh (eSBR pattern line 121)
# This makes the steering column rigid against the dashboard, so the wheel pivots cleanly.
w('        ["int_strw","dshl","dsh","f1l"],')
w('    ],')
w('},')
# ---------------- bmwi3_steer (props-only steering wheel)
# Pattern from eSBR sbr_steeringwheels.jbeam lines 1-14.
# The "steering" prop function automatically rotates the mesh around the int_strw -> midpoint(dshl,dsh) axis,
# driven by the global steering input. NO hydros needed in this part (the front suspension's hydros already
# drive the front wheels; the steering wheel mesh just animates to match).
w('"bmwi3_steer": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 steering wheel (FBX mesh)","value":100},')
w('    "slotType":"bmwi3_steer",')
w('    // Session 13: real steering wheel mesh from the FBX (2782 vertmeshes, 6 materials).')
w('    // The "steering" prop function rotates the mesh around the column axis using the steering input.')
w('    "props":[')
w('        ["func","mesh","idRef:","idX:","idY:","baseRotation","rotation","translation","min","max","offset","multiplier"],')
# Session 15: in-game test showed the wheel upside down. props.lua: angle = clamp(input*multiplier, min, max) + offset about
# the rotation axis (the column), so offset 180 rolls the mesh half a turn without touching the steering direction.
w('        ["steering","i3_steer","int_strw","dshl","dsh",{"x":0,"y":90,"z":180},{"x":0,"y":0,"z":1},{"x":0,"y":0,"z":0},-1000,1000,180,1,{"baseTranslation":{"x":0,"y":0,"z":0}}],')
w('    ],')
w('},')
w('}')
open(f"{OUT}/bmwi3_interior.jbeam",'w').write("\n".join(L)+"\n")

# ---- mass budget (add interior mass to the chassis solver's "extra" section)
bud_path = f"{OUT}/mass_budget.json"
bud = json.load(open(bud_path))
extra = bud.setdefault('extra', {})
int_mass = 3*INT_NODE_KG + STRW_KG   # 3 dash nodes + 1 steering column node = 2.5 kg total
int_y_mom = sum(INT_NODES[n][1] * (INT_NODE_KG if n != 'int_strw' else STRW_KG) for n in INT_NODES)
int_z_mom = sum(INT_NODES[n][2] * (INT_NODE_KG if n != 'int_strw' else STRW_KG) for n in INT_NODES)
extra['interior'] = dict(mass=int_mass, y_moment=int_y_mom, z_moment=int_z_mom)
json.dump(bud, open(bud_path, 'w'), indent=1)
print(f"interior: 4 nodes ({int_mass:.1f} kg), 1 torsionbar (steering column rigidity), 1 prop (steering wheel)")
