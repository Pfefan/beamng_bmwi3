#!/usr/bin/env python3
"""Generates bmwi3_doors.jbeam: opening front doors (A-pillar hinged) and rear-hinged coach doors (C-pillar hinged, no B-pillar)."""
import sys, os, json, math
import numpy as np
from bmwi3_structure import NODES as BODY_NODES, trigger_base_translation

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

DOOR_NODE_KG = 0.7
RIG_NODE_KG = 0.8
LATCH_NODE_KG = 0.4


def fmt(p):
    return f"{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}"


def mirror_map(d, side):
    s = 1 if side == 'l' else -1
    return {k: (s * v[0], v[1], v[2]) for k, v in d.items()}


# Left-side (+X) geometry fitted to doors.dae bounding boxes:
# doorFL: X[0.628, 1.014], Y[-0.828, +0.360], Z[0.429, 1.591]
# doorRL: X[0.587, 0.863], Y[+0.191, +0.917], Z[0.500, 1.591]
# Hinge nodes (1 & 7 front, 3 & 9 rear) share exact X=0.820 and Y so the hinge axis is vertical (level swing).
FRONT_BASE = {
    '1':  (0.820, -0.82, 0.54),   # lower A-pillar hinge
    '2':  (0.860, -0.24, 0.54),
    '3':  (0.860,  0.34, 0.54),
    '4':  (0.860, -0.82, 0.90),
    '5':  (0.870, -0.24, 0.90),
    '6':  (0.870,  0.34, 0.90),   # mid rear edge
    '7':  (0.820, -0.82, 1.15),   # upper A-pillar hinge
    '8':  (0.810, -0.24, 1.15),
    '9':  (0.810,  0.34, 1.15),   # belt rear edge (handle area)
    '10': (0.640, -0.35, 1.56),   # window frame front-top
    '11': (0.630,  0.32, 1.56),   # window frame rear-top
    '14': (0.520, -0.24, 0.85),   # rigidifier (inboard)
}

REAR_BASE = {
    '1':  (0.855,  0.20, 0.54),   # lower front edge
    '2':  (0.855,  0.55, 0.54),
    '3':  (0.820,  0.90, 0.54),   # lower C-pillar hinge
    '4':  (0.865,  0.20, 0.90),   # mid front edge
    '5':  (0.865,  0.55, 0.90),
    '6':  (0.860,  0.90, 0.90),
    '7':  (0.805,  0.20, 1.15),   # belt front edge (handle area)
    '8':  (0.805,  0.55, 1.15),
    '9':  (0.820,  0.90, 1.15),   # upper C-pillar hinge
    '10': (0.625,  0.22, 1.56),   # window frame front-top
    '11': (0.605,  0.88, 1.56),   # window frame rear-top
    '14': (0.520,  0.55, 0.85),   # rigidifier (inboard)
}


def dist(a, b):
    return float(np.linalg.norm(np.array(a) - np.array(b)))


def swing_ratio(hinge_pt, edge_pt, anchor_pt, open_deg, side, is_front):
    """Exact beam length & ratio for a door swinging outward by open_deg around its vertical hinge."""
    s = 1 if side == 'l' else -1
    dx = edge_pt[0] - hinge_pt[0]
    dy = edge_pt[1] - hinge_pt[1]
    th = -math.radians(open_deg) * (s if is_front else -s)
    c, sn = math.cos(th), math.sin(th)
    open_pt = (hinge_pt[0] + dx * c - dy * sn, hinge_pt[1] + dx * sn + dy * c, edge_pt[2])
    L0 = dist(edge_pt, anchor_pt)
    L1 = dist(open_pt, anchor_pt)
    return L0, L1, L1 / L0


def emit_door(w, is_front, side, mass_acc):
    tag = ('F' if is_front else 'R') + ('L' if side == 'l' else 'R')
    pfx = 'df' if is_front else 'dr'
    part = f'bmwi3_door_{tag}'
    mesh = f'bmwi3_door_{tag}'
    grp = f'bmwi3_door_{tag}'
    action = f'door_{tag}'
    coupler = f'door_{tag}_coupler'
    n = lambda k: f'{pfx}{k}{side}'
    latch_node = f'{pfx}14{side*2}'

    pts = mirror_map(FRONT_BASE if is_front else REAR_BASE, side)
    body_latch = f'd4{side}' if is_front else f's3{side}'
    latch_pt = BODY_NODES[body_latch]
    edge_k = '6' if is_front else '4'
    hinge_k = '1' if is_front else '3'
    force_anchor = 't3'

    for k, p in pts.items():
        wt = RIG_NODE_KG if k == '14' else DOOR_NODE_KG
        mass_acc['mass'] += wt
        mass_acc['y_moment'] += wt * p[1]
        mass_acc['z_moment'] += wt * p[2]
    mass_acc['mass'] += LATCH_NODE_KG
    mass_acc['y_moment'] += LATCH_NODE_KG * latch_pt[1]
    mass_acc['z_moment'] += LATCH_NODE_KG * latch_pt[2]

    w(f'"{part}": {{')
    pos_label = f'{"Front" if is_front else "Rear Coach"} {"Left" if side == "l" else "Right"} Door'
    w(f'    "information":{{"authors":"bmwi3 project","name":"BMW i3 {pos_label}","value":600}},')
    w(f'    "slotType":"{part}",')
    if is_front:
        S = 'L' if side == 'l' else 'R'
        w('    "slots":[')
        w('        ["type","default","description"],')
        w(f'        ["bmwi3_mirror_{S}","bmwi3_mirror_{S}","{"Left" if side=="l" else "Right"} Side Mirror"],')
        w('    ],')
    w('    "flexbodies":[')
    w('        ["mesh","[group]:","nonFlexMaterials"],')
    w(f'        ["{mesh}",["{grp}"]],')
    w(f'        {{"deformGroup":"doorglass_{tag}_break","deformMaterialBase":"bmwi3_glass_{tag}","deformMaterialDamaged":"bmwi3_glass_dmg"}},')
    w(f'        ["bmwi3_doorglass_{tag}",["{grp}"],[]],')
    w('        {"deformGroup":""},')
    w('    ],')
    w('    "controller":[')
    w('        ["fileName"],')
    w(f'        ["advancedCouplerControl",{{"name":"{coupler}"}}],')
    w('    ],')
    # forceCid1/forceCid2 apply open/close force along centerline -> outer edge so the door swings cleanly.
    w(f'    "{coupler}":{{')
    w('        "couplerNodes":[')
    w('            ["cid1","cid2","autoCouplingStrength","autoCouplingRadius","autoCouplingLockRadius","autoCouplingSpeed","couplingStartRadius","breakGroup","forceCid1","forceCid2"],')
    w(f'            ["{body_latch}","{latch_node}",35000,0.015,0.006,0.25,0.12,"door{tag}_latch","{force_anchor}","{n(edge_k)}"],')
    w('        ],')
    w('        "groupType":"autoCoupling",')
    w('        "attachSoundVolume":1,')
    w('        "detachSoundVolume":1,')
    w(f'        "soundNode:":["{latch_node}"],')
    w('        "attachSoundEvent":"event:>Vehicle>Latches>Door>modern_09_close",')
    w('        "detachSoundEvent":"event:>Vehicle>Latches>Door>modern_03_open",')
    w('        "breakSoundEvent":"",')
    w(f'        "openForceMagnitude":{44 if is_front else 34},')
    w('        "openForceDuration":0.45,')
    w(f'        "closeForceMagnitude":{120 if is_front else 115},')
    w(f'        "closeForceDuration":{0.75 if is_front else 0.80},')
    w('    },')
    s = 1 if side == 'l' else -1
    if is_front:
        t_ref, t_x, t_y = '9', '8', '6'
        ext_target, ext_sz = (s * 0.890, 0.155, 1.050), (0.18, 0.06, 0.05)
        int_target, int_sz = (s * 0.660, -0.320, 0.960), (0.16, 0.06, 0.05)
        eb = trigger_base_translation(pts, t_ref, t_x, t_y, ext_target, ext_sz)
        ib = trigger_base_translation(pts, t_ref, t_x, t_y, int_target, int_sz)
        w('    "triggers2":[')
        w('        ["id","idRef:","idX:","idY:","type","size","baseRotation","rotation","translation","baseTranslation"],')
        w(f'        ["{action}","{n(t_ref)}","{n(t_x)}","{n(t_y)}","box",{{"x":{ext_sz[0]:.3f},"y":{ext_sz[1]:.3f},"z":{ext_sz[2]:.3f}}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":{eb[0]:.4f},"y":{eb[1]:.4f},"z":{eb[2]:.4f}}},{{"color":[1,0.5,0,1]}}],')
        w(f'        ["{action}_int","{n(t_ref)}","{n(t_x)}","{n(t_y)}","box",{{"x":{int_sz[0]:.3f},"y":{int_sz[1]:.3f},"z":{int_sz[2]:.3f}}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":{ib[0]:.4f},"y":{ib[1]:.4f},"z":{ib[2]:.4f}}},{{"color":[1,0.5,0,1]}}],')
        w('    ],')
        w('    "actionsEnabled":[')
        w('        ["id"],')
        w(f'        ["{action}"],')
        w('    ],')
        w('    "triggerEventLinks2":[')
        w('        ["triggerId:triggers2","triggerInput","inputAction"],')
        w(f'        ["{action}","action0","{action}"],')
        w(f'        ["{action}_int","action0","{action}"],')
        w('    ],')
    else:
        t_ref, t_x, t_y = '7', '8', '4'
        ext_target, ext_sz = (s * 0.725, 0.265, 1.295), (0.14, 0.16, 0.16)
        eb = trigger_base_translation(pts, t_ref, t_x, t_y, ext_target, ext_sz)
        w('    "triggers2":[')
        w('        ["id","idRef:","idX:","idY:","type","size","baseRotation","rotation","translation","baseTranslation"],')
        w(f'        ["{action}","{n(t_ref)}","{n(t_x)}","{n(t_y)}","box",{{"x":{ext_sz[0]:.3f},"y":{ext_sz[1]:.3f},"z":{ext_sz[2]:.3f}}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":{eb[0]:.4f},"y":{eb[1]:.4f},"z":{eb[2]:.4f}}},{{"color":[1,0.5,0,1]}}],')
        w('    ],')
        w('    "actionsEnabled":[')
        w('        ["id"],')
        w(f'        ["{action}"],')
        w('    ],')
        w('    "triggerEventLinks2":[')
        w('        ["triggerId:triggers2","triggerInput","inputAction"],')
        w(f'        ["{action}","action0","{action}"],')
        w('    ],')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"nodeMaterial":"|NM_PLASTIC"},{"frictionCoef":0.5},')
    w('        {"selfCollision":false},{"collision":true},')
    w(f'        {{"group":"{grp}"}},{{"nodeWeight":{DOOR_NODE_KG}}},')
    for k in ('1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11'):
        w(f'        ["{n(k)}",{fmt(pts[k])}],')
    w('        {"collision":false},')
    w(f'        {{"nodeWeight":{RIG_NODE_KG}}},["{n("14")}",{fmt(pts["14"])}],')
    w(f'        {{"group":""}},{{"nodeWeight":{LATCH_NODE_KG}}},["{latch_node}",{fmt(latch_pt)}],')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('        {"beamSpring":351000,"beamDamp":70,"beamDeform":26000,"beamStrength":"FLT_MAX"},')
    grid = [
        ('1', '2'), ('2', '3'), ('4', '5'), ('5', '6'), ('7', '8'), ('8', '9'),
        ('1', '4'), ('2', '5'), ('3', '6'), ('4', '7'), ('5', '8'), ('6', '9'),
        ('1', '5'), ('2', '4'), ('2', '6'), ('3', '5'),
        ('4', '8'), ('5', '7'), ('5', '9'), ('6', '8'),
        ('1', '7'), ('2', '8'), ('3', '9'), ('1', '3'), ('4', '6'), ('7', '9'),
        ('7', '10'), ('8', '10'), ('8', '11'), ('9', '11'), ('10', '11'),
        ('4', '10'), ('6', '11'),
    ]
    for a, b in grid:
        w(f'        ["{n(a)}","{n(b)}"],')
    # Breakable tempered door window glass diagonals (survive normal slamming ~0.04% strain, shatter on side impacts)
    w('        {"disableMeshBreaking":true,"disableTriangleBreaking":true},')
    w('        {"beamSpring":250000,"beamDamp":25,"beamDeform":1400,"beamStrength":2600,"deformLimitExpansion":1.05},')
    w(f'        {{"deformGroup":"doorglass_{tag}_break","deformationTriggerRatio":0.004,"deformSound":"event:>Destruction>Vehicle>Glass>glassbreaksound5","deformVolume":0.6}},')
    for a, b in (('7', '11'), ('9', '10'), ('4', '11'), ('6', '10')):
        w(f'        ["{n(a)}","{n(b)}"],')
    w('        {"disableMeshBreaking":false,"disableTriangleBreaking":false,"deformLimitExpansion":"","deformGroup":"","deformationTriggerRatio":"","deformSound":"","deformVolume":""},')
    w('        {"beamSpring":251000,"beamDamp":70,"beamDeform":18000,"beamStrength":"FLT_MAX"},')
    for k in ('1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11'):
        w(f'        ["{n("14")}","{n(k)}"],')
    w('        {"beamSpring":201000,"beamDamp":25,"beamDeform":14000,"beamStrength":"FLT_MAX"},')
    latch_edge = ('3', '6', '9', '14') if is_front else ('1', '4', '7', '14')
    for k in latch_edge:
        w(f'        ["{latch_node}","{n(k)}"],')

    # Pop-open spring (matches SBR): compressed 1.0% when closed so unlatching pushes door free of striker.
    w('        {"beamType":"|SUPPORT","beamLongBound":8,"beamShortBound":1.0},')
    w('        {"beamSpring":12000,"beamDamp":300,"beamDeform":40000,"beamStrength":10000,"beamPrecompression":1.010},')
    w(f'        {{"breakGroup":"doorhinge_a_{tag}","breakGroupType":1}},')
    w(f'        ["{force_anchor}","{n(edge_k)}"],')
    w('        {"breakGroupType":0,"breakGroup":"","beamPrecompression":1.0},')

    # Door jamb |SUPPORT stops (matches SBR): zero force swinging outward, damped stop when closed.
    w('        {"beamType":"|SUPPORT","beamLongBound":5,"beamShortBound":1.0},')
    w('        {"beamSpring":350000,"beamDamp":50,"beamDeform":12000,"beamStrength":150000,"beamPrecompression":1.0},')
    if is_front:
        stops = [
            (n('2'), f'f2{side}'), (n('3'), f'f3{side}'), (n('3'), 't3'),
            (n('9'), 't3'), (n('9'), f'r3{side}'),
            (n('10'), 'r2'), (n('11'), 'r3'),
        ]
    else:
        stops = [
            (n('1'), f'f3{side}'), (n('2'), f'f4{side}'), (n('1'), 't3'),
            (n('7'), 't3'), (n('7'), f'r4{side}'),
            (n('10'), 'r4'), (n('11'), 'r5'),
        ]
    for a, b in stops:
        w(f'        ["{a}","{b}"],')
    w('        {"beamPrecompression":1.0},')

    # Breakable 2-point hinges (vertical axis: top + bottom hinge nodes only -> pure 1-DOF rotation, full 3D triangulation).
    w('        {"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('        {"beamSpring":451000,"beamDamp":40,"beamDeform":22000,"beamStrength":85000},')
    if is_front:
        w(f'        {{"breakGroup":"doorhinge_a_{tag}"}},')
        for b in (f'b1{side}', f'c0{side*2}', f'd1{side}', f'dw1{side}', f'r1{side}'):
            w(f'        ["{n("7")}","{b}"],')
        w(f'        {{"breakGroup":"doorhinge_b_{tag}"}},')
        for b in (f's1{side}', f'f1{side*2}', f'd1{side}', f'dw1{side}', f's2{side}'):
            w(f'        ["{n("1")}","{b}"],')
    else:
        w(f'        {{"breakGroup":"doorhinge_a_{tag}"}},')
        for b in (f'b5{side}', f'b6{side}', f'd5{side}', f'q1{side}', f'bh1{side}', f'r5{side}'):
            w(f'        ["{n("9")}","{b}"],')
        w(f'        {{"breakGroup":"doorhinge_b_{tag}"}},')
        for b in (f's5{side}', f'f5{side*2}', f'd5{side}', f'q1{side}', f'bh1{side}', f's4{side}'):
            w(f'        ["{n("3")}","{b}"],')
    w('        {"breakGroup":""},')

    # Viscous swing damping (kept low for 0.7 kg door nodes so damping never chatters)
    w(f'        {{"beamSpring":0,"beamDamp":{14 if is_front else 12},"beamDeform":25000,"beamStrength":150000}},')
    w(f'        {{"breakGroup":"doorhinge_a_{tag}"}},')
    w(f'        ["{n("3" if is_front else "1")}","t2"],')
    w(f'        {{"breakGroup":"doorhinge_b_{tag}"}},')
    w(f'        ["{n("9" if is_front else "7")}","t2"],')
    w('        {"breakGroup":""},')

    # 2-stage detent & max-open stop (matches sbr_doordetent pattern, distinct node pairs)
    det_anchor = f'f2{side}' if is_front else f'f4{side}'
    _, _, r_mid = swing_ratio(pts[hinge_k], pts['5'], BODY_NODES[det_anchor], 38, side, is_front)
    _, _, r_hi = swing_ratio(pts[hinge_k], pts['8'], BODY_NODES[det_anchor], 62 if is_front else 66, side, is_front)
    _, _, r_max = swing_ratio(pts[hinge_k], pts['5'], BODY_NODES['t2'], 68 if is_front else 72, side, is_front)
    w('        {"beamLimitSpring":0,"beamLimitDamp":0},')
    w('        {"beamType":"|BOUNDED","beamLongBound":0.15,"beamShortBound":0.10},')
    w(f'        {{"beamPrecompression":{r_mid:.3f},"beamSpring":75,"beamDamp":22,"beamStrength":8000}},')
    w(f'        {{"breakGroup":"doorhinge_a_{tag}"}},')
    w(f'        ["{n("5")}","{det_anchor}",{{"boundZone":0.02}}],')
    w(f'        {{"beamPrecompression":{r_hi:.3f}}},')
    w(f'        ["{n("8")}","{det_anchor}",{{"boundZone":0.02}}],')
    w(f'        {{"beamType":"|BOUNDED","beamLongBound":{max(0.2, r_max - 1.0):.3f},"beamShortBound":0.2}},')
    w('        {"beamPrecompression":1.0,"beamSpring":0,"beamDamp":0},')
    w('        {"beamLimitSpring":4500,"beamLimitDamp":140},')
    w(f'        ["{n("5")}","t2",{{"boundZone":0.08}}],')
    w('        {"breakGroup":""},')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('    ],')
    w('    "triangles":[')
    w('        ["id1:","id2:","id3:"],')
    w(f'        {{"groundModel":"plastic"}},{{"dragCoef":6,"liftCoef":4}},{{"group":"{grp}"}},')
    tris = [
        ('1', '2', '5'), ('1', '5', '4'), ('2', '3', '6'), ('2', '6', '5'),
        ('4', '5', '8'), ('4', '8', '7'), ('5', '6', '9'), ('5', '9', '8'),
    ]
    for a, b, c in tris:
        if side == 'r':
            a, c = c, a
        w(f'        ["{n(a)}","{n(b)}","{n(c)}"],')
    w('        {"group":""},')
    w('    ],')
    w('},')


L = []
w = L.append
mass_acc = dict(mass=0.0, y_moment=0.0, z_moment=0.0)
w('{')
for is_front in (True, False):
    for side in ('l', 'r'):
        emit_door(w, is_front, side, mass_acc)
w('}')
open(os.path.join(OUT, 'bmwi3_doors.jbeam'), 'w').write('\n'.join(L) + '\n')

bud_path = os.path.join(OUT, 'mass_budget.json')
bud = json.load(open(bud_path))
bud['extra']['doors'] = mass_acc
json.dump(bud, open(bud_path, 'w'), indent=1)
print(f"Generated bmwi3_doors.jbeam: 4 opening doors (FL/FR + rear-hinged RL/RR), total {mass_acc['mass']:.1f} kg.")
