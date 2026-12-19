#!/usr/bin/env python3
"""Generates bmwi3_hood.jbeam: cowl-hinged opening front frunk hood with gas struts and hoodCatchCoupler."""
import json
import math
import os
import sys
from bmwi3_structure import NODES as BODY_NODES, trigger_base_translation

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

PANEL_NODE_KG = 0.8
RIG_NODE_KG = 1.0
LATCH_NODE_KG = 0.5

HINGE_Y, HINGE_Z = -1.120, 1.230

# Fitted to bmwi3_hood (X[-0.771,+0.771] Y[-1.907,-1.098] Z[+0.891,+1.252]).
# Rear corner hinge nodes hd1l/hd1r share exact (Y, Z) = (-1.120, 1.230) so rear tips clear fenders cleanly.
NODES = {
    'hd1l': ( 0.720, HINGE_Y, HINGE_Z),
    'hd1':  ( 0.000, -1.390,  1.215),
    'hd1r': (-0.720, HINGE_Y, HINGE_Z),
    'hd2l': ( 0.690, -1.520,  1.110),
    'hd2':  ( 0.000, -1.580,  1.175),
    'hd2r': (-0.690, -1.520,  1.110),
    'hd3l': ( 0.540, -1.800,  1.030),
    'hd3':  ( 0.000, -1.880,  1.010),
    'hd3r': (-0.540, -1.800,  1.030),
    'hd4':  ( 0.000, -1.520,  0.880),  # under-hood rigidifier
    'hd5':  BODY_NODES['fb3'],         # latch node aligned to chassis nose striker fb3
}


def fmt(p):
    return f"{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}"


def strut_ratio(node_pt, anchor_pt, open_deg):
    """Exact strut extension ratio L(open_deg)/L(0) for front-up rotation about X-axis through (HINGE_Y, HINGE_Z)."""
    th = math.radians(open_deg)
    c, s = math.cos(th), math.sin(th)
    dy, dz = node_pt[1] - HINGE_Y, node_pt[2] - HINGE_Z
    open_pt = (node_pt[0], HINGE_Y + dy * c + dz * s, HINGE_Z - dy * s + dz * c)
    l0 = math.dist(node_pt, anchor_pt)
    l1 = math.dist(open_pt, anchor_pt)
    return l0, l1, l1 / l0


def main():
    mass_acc = dict(mass=0.0, y_moment=0.0, z_moment=0.0)
    for k, p in NODES.items():
        wt = RIG_NODE_KG if k == 'hd4' else LATCH_NODE_KG if k == 'hd5' else PANEL_NODE_KG
        mass_acc['mass'] += wt
        mass_acc['y_moment'] += wt * p[1]
        mass_acc['z_moment'] += wt * p[2]

    L = []
    w = L.append
    w('{')
    w('"bmwi3_hood": {')
    w('    "information":{"authors":"bmwi3 project","name":"BMW i3 Front Frunk Hood","value":650},')
    w('    "slotType":"bmwi3_hood",')
    w('    "flexbodies":[')
    w('        ["mesh","[group]:","nonFlexMaterials"],')
    w('        ["bmwi3_hood",["bmwi3_hood"]],')
    w('    ],')
    w('    "controller":[')
    w('        ["fileName"],')
    w('        ["advancedCouplerControl",{"name":"hoodCatchCoupler"}],')
    w('    ],')
    # Single-action electric frunk release: forceCid1 (fc1) -> forceCid2 (hd3) lifts straight up / pulls straight down.
    w('    "hoodCatchCoupler":{')
    w('        "couplerNodes":[')
    w('            ["cid1","cid2","autoCouplingStrength","autoCouplingRadius","autoCouplingLockRadius","autoCouplingSpeed","couplingStartRadius","breakGroup","forceCid1","forceCid2"],')
    w('            ["fb3","hd5",48000,0.02,0.006,0.25,0.14,"hood_latch","fc1","hd3"],')
    w('        ],')
    w('        "groupType":"autoCoupling",')
    w('        "attachSoundVolume":1,')
    w('        "detachSoundVolume":1,')
    w('        "soundNode:":["hd5"],')
    w('        "attachSoundEvent":"event:>Vehicle>Latches>Hood>modern_01_close",')
    w('        "detachSoundEvent":"event:>Vehicle>Latches>Hood>modern_01_open_hood",')
    w('        "breakSoundEvent":"",')
    w('        "openForceMagnitude":40,')
    w('        "openForceDuration":0.35,')
    w('        "closeForceMagnitude":220,')
    w('        "closeForceDuration":1.3,')
    w('    },')
    ext_sz = (0.24, 0.10, 0.08)
    int_sz = (0.10, 0.10, 0.10)
    eb = trigger_base_translation(NODES, 'hd3', 'hd3l', 'hd2', (0.0, -1.895, 1.020), ext_sz)
    ib = trigger_base_translation(BODY_NODES, 'f1ll', 'f1l', 'd1l', (0.640, -0.840, 0.780), int_sz)
    w('    "triggers2":[')
    w('        ["id","idRef:","idX:","idY:","type","size","baseRotation","rotation","translation","baseTranslation"],')
    w(f'        ["hood","hd3","hd3l","hd2","box",{{"x":{ext_sz[0]:.3f},"y":{ext_sz[1]:.3f},"z":{ext_sz[2]:.3f}}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":{eb[0]:.4f},"y":{eb[1]:.4f},"z":{eb[2]:.4f}}},{{"color":[1,0.5,0,1]}}],')
    w(f'        ["hood_int","f1ll","f1l","d1l","box",{{"x":{int_sz[0]:.3f},"y":{int_sz[1]:.3f},"z":{int_sz[2]:.3f}}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":{ib[0]:.4f},"y":{ib[1]:.4f},"z":{ib[2]:.4f}}},{{"color":[1,0.5,0,1]}}],')
    w('    ],')
    w('    "actionsEnabled":[')
    w('        ["id"],')
    w('        ["hoodCatch"],')
    w('    ],')
    w('    "triggerEventLinks2":[')
    w('        ["triggerId:triggers2","triggerInput","inputAction"],')
    w('        ["hood","action0","hoodCatch"],')
    w('        ["hood_int","action0","hoodCatch"],')
    w('    ],')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"nodeMaterial":"|NM_PLASTIC"},{"frictionCoef":0.5},')
    w('        {"collision":true},{"selfCollision":false},')
    w(f'        {{"group":"bmwi3_hood"}},{{"nodeWeight":{PANEL_NODE_KG}}},')
    for k in ('hd1l', 'hd1', 'hd1r', 'hd2l', 'hd2', 'hd2r', 'hd3l', 'hd3', 'hd3r'):
        w(f'        ["{k}",{fmt(NODES[k])}],')
    w('        {"collision":false},{"selfCollision":false},{"group":""},')
    w(f'        ["hd4",{fmt(NODES["hd4"])},{{"nodeWeight":{RIG_NODE_KG}}}],')
    w(f'        ["hd5",{fmt(NODES["hd5"])},{{"nodeWeight":{LATCH_NODE_KG}}}],')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')

    # Panel skin grid, diagonals, and longitudinal stiffness
    w('        {"beamSpring":320000,"beamDamp":75,"beamDeform":14000,"beamStrength":"FLT_MAX"},')
    rows = [('hd1l', 'hd1', 'hd1r'), ('hd2l', 'hd2', 'hd2r'), ('hd3l', 'hd3', 'hd3r')]
    panel_edges = []
    for r in rows:
        panel_edges += [(r[0], r[1]), (r[1], r[2]), (r[0], r[2])]
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        for j in range(3):
            panel_edges.append((a[j], b[j]))
        panel_edges += [(a[0], b[1]), (a[1], b[0]), (a[1], b[2]), (a[2], b[1])]
    panel_edges += [('hd1l', 'hd3l'), ('hd1', 'hd3'), ('hd1r', 'hd3r')]
    for a, b in panel_edges:
        w(f'        ["{a}","{b}"],')

    # Rigidifier and latch mount
    w('        {"beamSpring":260000,"beamDamp":75,"beamDeform":9000,"beamStrength":"FLT_MAX"},')
    for k in ('hd1l', 'hd1', 'hd1r', 'hd2l', 'hd2', 'hd2r', 'hd3l', 'hd3', 'hd3r'):
        w(f'        ["hd4","{k}"],')
    for k in ('hd3', 'hd3l', 'hd3r', 'hd2', 'hd4'):
        w(f'        ["hd5","{k}"],')

    # Cowl hinges: ONLY hd1l and hd1r connect to chassis via |NORMAL beams
    w('        {"beamSpring":320000,"beamDamp":85,"beamDeform":22000,"beamStrength":85000},')
    w('        {"breakGroup":"hoodhinge_L"},')
    for b in ('c0ll', 'c0l', 'ft2l', 'dw1l', 'fu2l', 'b2l'):
        w(f'        ["hd1l","{b}"],')
    w('        {"breakGroup":"hoodhinge_R"},')
    for b in ('c0rr', 'c0r', 'ft2r', 'dw1r', 'fu2r', 'b2r'):
        w(f'        ["hd1r","{b}"],')
    w('        {"breakGroup":""},')

    # Gas struts (limitSpring=0 so precompression never triggers hard limits) anchored on front upper rails fu2l/fu2r
    _, _, r_strut = strut_ratio(NODES['hd2l'], BODY_NODES['fu2l'], 52.0)
    w('        {"beamType":"|BOUNDED","beamLongBound":1.0,"beamShortBound":1.0,"beamLimitSpring":0,"beamLimitDamp":0},')
    w(f'        {{"beamPrecompression":{r_strut * 1.32:.3f},"beamSpring":190,"beamDamp":80,"beamDeform":8000,"beamStrength":35000}},')
    w('        {"breakGroup":"hoodhinge_L"},')
    w('        ["hd2l","fu2l"],')
    w('        {"breakGroup":"hoodhinge_R"},')
    w('        ["hd2r","fu2r"],')
    # Separate open-angle limiter (beamPrecompression=1.0 so 0 force until 52 deg)
    _, _, r_lim = strut_ratio(NODES['hd3l'], BODY_NODES['fu2l'], 52.0)
    w(f'        {{"beamPrecompression":1.0,"beamLongBound":{r_lim - 1.0:.3f},"beamShortBound":0.95}},')
    w('        {"beamSpring":0,"beamDamp":0,"beamLimitSpring":8000,"beamLimitDamp":240,"beamDeform":12000,"beamStrength":45000},')
    w('        {"breakGroup":"hoodhinge_L"},')
    w('        ["hd3l","fu2l",{"boundZone":0.06}],')
    w('        {"breakGroup":"hoodhinge_R"},')
    w('        ["hd3r","fu2r",{"boundZone":0.06}],')
    w('        {"breakGroup":""},')

    # Stiff downward |SUPPORT stops (zero force when opening upward; prevents hood folding into frunk in frontal crashes)
    w('        {"beamType":"|SUPPORT","beamLongBound":8,"beamShortBound":1.0,"beamPrecompression":0.985},')
    w('        {"beamSpring":380000,"beamDamp":55,"beamDeform":18000,"beamStrength":250000},')
    for a, b in (
        ('hd3l', 'fu1l'), ('hd3r', 'fu1r'), ('hd3', 'fx1'),
        ('hd3l', 'fx1l'), ('hd3r', 'fx1r'),
        ('hd2l', 'ft1l'), ('hd2r', 'ft1r'), ('hd2', 'fx2'), ('hd2l', 'fx2l'), ('hd2r', 'fx2r'),
    ):
        w(f'        ["{a}","{b}"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('    ],')
    w('    "triangles":[')
    w('        ["id1:","id2:","id3:"],')
    w('        {"groundModel":"plastic"},{"dragCoef":8,"liftCoef":8},{"group":"bmwi3_hood"},')
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        for j in range(2):
            w(f'        ["{a[j]}","{b[j+1]}","{b[j]}"],')
            w(f'        ["{a[j]}","{a[j+1]}","{b[j+1]}"],')
    w('        {"group":""},')
    w('    ],')
    w('},')
    w('}')

    open(os.path.join(OUT, 'bmwi3_hood.jbeam'), 'w').write('\n'.join(L) + '\n')
    bud_path = os.path.join(OUT, 'mass_budget.json')
    bud = json.load(open(bud_path))
    bud['extra']['hood'] = mass_acc
    json.dump(bud, open(bud_path, 'w'), indent=1)
    print(f"Generated bmwi3_hood.jbeam: {len(NODES)} nodes, {mass_acc['mass']:.1f} kg, strut={r_strut:.3f}, lim@52deg={r_lim:.3f}.")


if __name__ == '__main__':
    main()
