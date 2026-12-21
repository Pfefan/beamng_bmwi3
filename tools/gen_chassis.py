#!/usr/bin/env python3
"""Generates bmwi3_chassis.jbeam: the main part with the body structure from bmwi3_structure.py.

Node weights are balanced so the whole vehicle hits the mass, axle split and CG height targets:
weight = zone weight * (a + b*y + c*z), solved from the masses the other generators recorded in
mass_budget.json. Run after gen_suspension.py, gen_drivetrain.py and gen_interior.py.

Usage: gen_chassis.py <outdir>/bmwi3_chassis.jbeam
"""
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

from bmwi3_params import M_TARGET, TRACK_F, TRACK_R, TIRE_R, HUB_Z, Y_F, Y_R
from bmwi3_structure import BEAMS, NODES, NODE_ZONES, PLASTIC_ZONES, SKIN_NODES, TRIANGLES, ZONES, beam_properties

OUT = sys.argv[1]
MIN_NODE_KG = 0.8       # lighter nodes would need softer beams to stay stable at 2000 Hz
# Tire sweep envelope (Session 15): front steers about the kingpin, rear is fixed; 120 mm bump travel.
WELL_RADIUS_F = math.hypot(TIRE_R, 0.0775 + 0.05) + 0.03   # front: tire radius + half-width/kingpin offset + 3 cm margin
WELL_RADIUS_R = TIRE_R + 0.02                               # rear: unsteered tire radius + 2 cm margin
WELL_HALF_W_R = 0.0775 + 0.04                               # rear: half tire width + 4 cm lateral margin
WELL_BUMP = 0.12


def _point_segment_distance(p, a, b):
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0.0, 1.0)
    return np.linalg.norm(p - (a + t * (b - a)))


DOOR_OPENING_INTERIOR = {f'{p}{i}{s}' for p in ('d', 'b') for i in (2, 3, 4) for s in ('l', 'r')}
DOOR_OPENING_RING = {f'{p}{i}{s}' for p in ('s', 'd', 'b') for i in range(1, 6) for s in ('l', 'r')} | {f'r{i}{s}' for i in range(2, 6) for s in ('l', 'r')}
DOOR_JAMB_NO_SELFCOLLISION = (
    {f's{i}{s}' for i in range(1, 6) for s in ('l', 'r')}
    | {f'{p}{i}{s}' for p in ('d', 'b') for i in (1, 5) for s in ('l', 'r')}
    | {'fb1', 'fb1l', 'fb1r', 'fb1ll', 'fb1rr', 'fb2', 'fb2l', 'fb2r', 'fb2ll', 'fb2rr',
       'fb3', 'fb3l', 'fb3r', 'fb3ll', 'fb3rr', 'fe1l', 'fe1r', 'fe2l', 'fe2r',
       'c0', 'c0l', 'c0r', 'c0ll', 'c0rr', 'h1ll', 'h1rr', 'h2ll', 'h2rr',
       'r6', 'r6l', 'r6r', 'dp1l', 'dp1r', 'b7l', 'b7r', 'rb3', 'rb3l', 'rb3r', 'rb3ll', 'rb3rr'}
)
TAILGATE_OPENING_INTERIOR = {'g1', 'g1l', 'g1r', 'g2', 'g2l', 'g2r', 'r7', 'r7l', 'r7r'}
HOOD_OPENING_INTERIOR = {'h1', 'h1l', 'h1r', 'h2', 'h2l', 'h2r'}
CLOSURE_OPENING_INTERIOR = DOOR_OPENING_INTERIOR | TAILGATE_OPENING_INTERIOR | HOOD_OPENING_INTERIOR


def closure_opening_triangles():
    """Chassis outer faces covered by opening doors, tailgate, and hood (moving panels carry collision instead)."""
    door_tris = {t for t in TRIANGLES if any(n in DOOR_OPENING_INTERIOR for n in t) and all(n in DOOR_OPENING_RING for n in t)}
    tail_tris = {t for t in TRIANGLES if any(n in TAILGATE_OPENING_INTERIOR for n in t)}
    hood_tris = {t for t in TRIANGLES if any(n in HOOD_OPENING_INTERIOR for n in t)}
    return door_tris | tail_tris | hood_tris


def wheel_well_triangles():
    """Collision triangles that reach into a tire's sweep envelope (sampled on the triangle surface)."""
    wells = set()
    for is_front, track, y in ((True, TRACK_F, Y_F), (False, TRACK_R, Y_R)):
        for side in (1, -1):
            cx = side * track / 2
            a = np.array([cx, y, HUB_Z]); b = a + [0, 0, WELL_BUMP]
            for tri in TRIANGLES:
                p0, p1, p2 = (np.array(NODES[n]) for n in tri)
                for u in np.linspace(0, 1, 9):
                    for v in np.linspace(0, 1 - u, max(2, int(round(9 * (1 - u))))):
                        p = p0 + u * (p1 - p0) + v * (p2 - p0)
                        if is_front:
                            hit = _point_segment_distance(p, a, b) < WELL_RADIUS_F
                        else:
                            # Unsteered rear wheel: cylinder along X around the hub bump segment
                            z_clamped = min(max(p[2], HUB_Z), HUB_Z + WELL_BUMP)
                            hit = abs(p[0] - cx) < WELL_HALF_W_R and math.hypot(p[1] - y, p[2] - z_clamped) < WELL_RADIUS_R
                        if hit:
                            wells.add(tri)
                            break
                    if tri in wells:
                        break
    return wells


def balanced_weights():
    budget = json.load(open(os.path.join(os.path.dirname(os.path.abspath(OUT)), 'mass_budget.json')))
    extra = budget['extra'].values()
    targets = np.array([
        M_TARGET - budget['suspension_and_wheel_mass_kg'] - sum(e['mass'] for e in extra),
        M_TARGET * budget['cg_target_y'] - budget['y_moment'] - sum(e['y_moment'] for e in extra),
        M_TARGET * budget['cg_target_z'] - budget['z_moment'] - sum(e['z_moment'] for e in extra),
    ])
    names = list(NODES)
    base = np.array([ZONES[NODE_ZONES[n]]['weight'] for n in names])
    position = np.array([NODES[n] for n in names])
    shape = np.column_stack([np.ones(len(names)), position[:, 1], position[:, 2]])
    moments = np.column_stack([np.ones(len(names)), position[:, 1], position[:, 2]])
    coefficients = np.linalg.solve(moments.T @ (base[:, None] * shape), targets)
    weights = base * (shape @ coefficients)
    if weights.min() < MIN_NODE_KG:
        sys.exit(f'mass balance needs a {weights.min():.2f} kg node ({names[int(weights.argmin())]}); '
                 f'adjust the zone weights in bmwi3_structure.py')
    return dict(zip(names, weights)), targets[0]


def aero_props(tri):
    pts = np.array([NODES[n] for n in tri])
    c = pts.mean(axis=0)
    cr = np.cross(pts[1] - pts[0], pts[2] - pts[0])
    ln = np.linalg.norm(cr)
    if ln < 1e-8:
        return (6, 4)
    n = cr / ln
    if n[2] < -0.6:
        return (2, 0)
    if n[2] > 0.6 and c[1] > -0.6:
        return (7, 3)
    if c[1] < -1.65:
        return (2, 0)
    if c[1] < -0.6 and c[2] > 1.15:
        return (10, 10)
    if c[1] > 1.65:
        return (10, 3)
    return (6, 4)


def main():
    weights, body_mass = balanced_weights()
    out = []
    w = out.append
    w('{')
    w('"bmwi3_chassis": {')
    w('    "information":{"authors":"bmwi3 project","name":"BMW i3 Body Structure (CFRP LifeDrive)","value":20000},')
    w('    "slotType":"main",')
    w('    "slots":[')
    w('        ["type","default","description"],')
    w('        ["bmwi3_DSE","bmwi3_DSE","Driving & Safety Electronics (ABS / DSC / ARB / Drive Modes)"],')
    w('        ["bmwi3_suspension_F","bmwi3_suspension_F","Front Suspension"],')
    w('        ["bmwi3_suspension_R","bmwi3_suspension_R","Rear Suspension"],')
    w('        ["bmwi3_engine","bmwi3_motor_R","Rear Electric Motor",{"coreSlot":true}],')
    w('        ["bmwi3_battery","bmwi3_battery_120","Battery Pack",{"coreSlot":true}],')
    w('        ["bmwi3_interior","bmwi3_interior","Interior (dashboard, steering column)",{"coreSlot":true}],')
    w('        ["bmwi3_body","bmwi3_body","Body (flexbody mesh)",{"coreSlot":true}],')
    w('        ["bmwi3_interior_mesh","bmwi3_interior_mesh","Interior Mesh",{"coreSlot":true}],')
    w('        ["bmwi3_door_FL","bmwi3_door_FL","Front Left Door"],')
    w('        ["bmwi3_door_FR","bmwi3_door_FR","Front Right Door"],')
    w('        ["bmwi3_door_RL","bmwi3_door_RL","Rear Left Coach Door"],')
    w('        ["bmwi3_door_RR","bmwi3_door_RR","Rear Right Coach Door"],')
    w('        ["bmwi3_tailgate","bmwi3_tailgate","Rear Tailgate"],')
    w('        ["bmwi3_hood","bmwi3_hood","Front Frunk Hood"],')
    w('        ["bmwi3_bumper_F","bmwi3_bumper_F","Front Bumper"],')
    w('        ["bmwi3_fender_FL","bmwi3_fender_FL","Front Left Fender"],')
    w('        ["bmwi3_fender_FR","bmwi3_fender_FR","Front Right Fender"],')
    w('    ],')
    w('    "controller":[["fileName"],["vehicleController",{}]],')
    w('    "refNodes":[')
    w('        ["ref:","back:","left:","up:"],')
    w('        ["f3","f4","f3l","t3"],')
    w('    ],')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"collision":true},{"frictionCoef":0.6},{"group":"bmwi3_chassis"},')
    by_kind = defaultdict(list)
    for name in NODES:
        self_col = (name in SKIN_NODES) and (name not in (CLOSURE_OPENING_INTERIOR | DOOR_JAMB_NO_SELFCOLLISION))
        by_kind[(NODE_ZONES[name] in PLASTIC_ZONES, self_col)].append(name)
    for (plastic, skin), names in sorted(by_kind.items()):
        material = '|NM_PLASTIC' if plastic else '|NM_METAL'
        w(f'        {{"nodeMaterial":"{material}"}},{{"selfCollision":{"true" if skin else "false"}}},')
        for name in names:
            x, y, z = NODES[name]
            w(f'        ["{name}",{x:.3f},{y:.3f},{z:.3f},{{"nodeWeight":{weights[name]:.3f}}}],')
    w('        {"group":""},')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('        {"beamStrength":"FLT_MAX","deformLimitExpansion":1.1},')
    by_properties = defaultdict(list)
    for (a, b), cls in BEAMS.items():
        by_properties[beam_properties(a, b, cls)].append((a, b))
    for (spring, damp, deform), pairs in sorted(by_properties.items(), reverse=True):
        w(f'        {{"beamSpring":{spring:.0f},"beamDamp":{damp:.0f},"beamDeform":{deform:.0f}}},')
        for a, b in sorted(pairs):
            w(f'        ["{a}","{b}"],')
    w('        {"deformLimitExpansion":"","disableMeshBreaking":true,"disableTriangleBreaking":true},')
    # Breakable laminated windscreen glass cross-braces
    w('        {"beamSpring":550000,"beamDamp":40,"beamDeform":3200,"beamStrength":5500,"deformLimitExpansion":1.05},')
    w('        {"deformGroup":"windshield_break","deformationTriggerRatio":0.008,"deformSound":"event:>Destruction>Vehicle>Glass>impact_glass_windscreen_01","deformVolume":0.7},')
    for a, b in (('c0l', 'r2'), ('c0r', 'r2'), ('c0l', 'r1r'), ('c0r', 'r1l'), ('r1l', 'r2r'), ('r1r', 'r2l')):
        w(f'        ["{a}","{b}"],')
    # Breakable rear quarter glass diagonals
    w('        {"beamSpring":260000,"beamDamp":30,"beamDeform":1400,"beamStrength":2600,"deformLimitExpansion":1.05},')
    for s, S in (('l', 'L'), ('r', 'R')):
        w(f'        {{"deformGroup":"quarterglass_{S}_break","deformationTriggerRatio":0.005,"deformSound":"event:>Destruction>Vehicle>Glass>glassbreaksound5","deformVolume":0.6}},')
        for a, b in ((f'b5{s}', f'dp1{s}'), (f'b7{s}', f'r5{s}')):
            w(f'        ["{a}","{b}"],')
    # Breakable front headlight & rear lower bumper lamp deform triggers (survive 15 km/h taps, break on 25+ km/h hits)
    w('        {"beamSpring":140000,"beamDamp":25,"beamDeform":4500,"beamStrength":9500,"deformLimitExpansion":1.08},')
    for s, S in (('l', 'L'), ('r', 'R')):
        w(f'        {{"deformGroup":"headlight_{S}_break","deformationTriggerRatio":0.03,"deformSound":"event:>Destruction>Vehicle>Glass>impact_glass_headlight_01","deformVolume":0.6}},')
        for a, b in ((f'fc1{s}', f'ft1{s}'), (f'fb3{s*2}', f'ft1{s}'), (f'fb3{s}', f'fu1{s}')):
            w(f'        ["{a}","{b}"],')
        w(f'        {{"deformGroup":"rearlight_{S}_break","deformationTriggerRatio":0.03,"deformSound":"event:>Destruction>Vehicle>Glass>glassbreaksound1","deformVolume":0.5}},')
        for a, b in ((f'rc1{s}', f'rb2{s}'), (f'rc1{s*2}', f'rb3{s*2}')):
            w(f'        ["{a}","{b}"],')
    w('        {"disableMeshBreaking":false,"disableTriangleBreaking":false,"deformLimitExpansion":"","deformGroup":"","deformationTriggerRatio":"","deformSound":"","deformVolume":""},')
    w('    ],')
    w('    "triangles":[')
    w('        ["id1:","id2:","id3:"],')
    w('        {"groundModel":"metal"},{"triangleType":"NORMALTYPE"},')
    wells = wheel_well_triangles()
    closure_open = closure_opening_triangles()
    noncol = wells | closure_open
    by_aero = defaultdict(list)
    for tri in TRIANGLES:
        if tri not in noncol:
            by_aero[aero_props(tri)].append(tri)
    for (dc, lc), tris in sorted(by_aero.items()):
        w(f'        {{"dragCoef":{dc},"liftCoef":{lc}}},')
        for a, b, c in tris:
            w(f'        ["{a}","{b}","{c}"],')
    w('        {"triangleType":"NONCOLLIDABLE","dragCoef":5,"liftCoef":0},')
    for a, b, c in TRIANGLES:
        if (a, b, c) in wells and (a, b, c) not in closure_open:
            w(f'        ["{a}","{b}","{c}"],')
    w('        {"dragCoef":0,"liftCoef":0},')
    for a, b, c in TRIANGLES:
        if (a, b, c) in closure_open:
            w(f'        ["{a}","{b}","{c}"],')
    w('        {"triangleType":"NORMALTYPE","dragCoef":6,"liftCoef":4},')
    w('    ],')
    w('},')
    w('}')
    open(OUT, 'w').write('\n'.join(out) + '\n')
    light, heavy = min(weights.values()), max(weights.values())
    print(f'{len(NODES)} nodes, {len(BEAMS)} beams, {len(TRIANGLES)} triangles '
          f'({len(wells)} wheel-well + {len(closure_open)} closure-opening non-collidable); '
          f'body {body_mass:.1f} kg, node weights {light:.2f}..{heavy:.2f} kg')


main()
