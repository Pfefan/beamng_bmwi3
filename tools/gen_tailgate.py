#!/usr/bin/env python3
"""Generates bmwi3_tailgate.jbeam: top-hinged opening rear tailgate with gas struts and built-in tailgate coupler."""
import json
import math
import os
import sys
from bmwi3_structure import NODES as BODY_NODES, trigger_base_translation

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

PANEL_NODE_KG = 0.8
RIG_NODE_KG = 1.2
LATCH_NODE_KG = 0.5

HINGE_Y, HINGE_Z = 1.340, 1.640

# Fitted to bmwi3_hatch (X[-0.693,+0.693] Y[+1.295,+1.951] Z[+0.889,+1.672]).
# Top hinge nodes tg1l/tg1r share exact (Y, Z) = (1.340, 1.640) along the roof-spoiler seam.
NODES = {
    'tg1l': ( 0.480, HINGE_Y, HINGE_Z),
    'tg1':  ( 0.000, HINGE_Y, HINGE_Z),
    'tg1r': (-0.480, HINGE_Y, HINGE_Z),
    'tg2l': ( 0.530, 1.610,   1.540),
    'tg2':  ( 0.000, 1.640,   1.555),
    'tg2r': (-0.530, 1.610,   1.540),
    'tg3l': ( 0.640, 1.810,   1.240),
    'tg3':  ( 0.000, 1.915,   1.240),
    'tg3r': (-0.640, 1.810,   1.240),
    'tg4l': ( 0.680, 1.850,   0.930),
    'tg4':  ( 0.000, 1.940,   0.930),
    'tg4r': (-0.680, 1.850,   0.930),
    'tg5':  ( 0.000, 1.520,   1.180),  # inboard rigidifier
    'tg6':  BODY_NODES['rb3'],         # latch node aligned to chassis striker rb3
}


def fmt(p):
    return f"{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}"


def strut_ratio(node_pt, anchor_pt, open_deg):
    """Exact strut extension ratio L(open_deg)/L(0) for rotation upward about X-axis through (HINGE_Y, HINGE_Z)."""
    th = math.radians(open_deg)
    c, s = math.cos(th), math.sin(th)
    dy, dz = node_pt[1] - HINGE_Y, node_pt[2] - HINGE_Z
    open_pt = (node_pt[0], HINGE_Y + dy * c - dz * s, HINGE_Z + dy * s + dz * c)
    l0 = math.dist(node_pt, anchor_pt)
    l1 = math.dist(open_pt, anchor_pt)
    return l0, l1, l1 / l0


def main():
    mass_acc = dict(mass=0.0, y_moment=0.0, z_moment=0.0)
    for k, p in NODES.items():
        wt = RIG_NODE_KG if k == 'tg5' else LATCH_NODE_KG if k == 'tg6' else PANEL_NODE_KG
        mass_acc['mass'] += wt
        mass_acc['y_moment'] += wt * p[1]
        mass_acc['z_moment'] += wt * p[2]

    L = []
    w = L.append
    w('{')
    w('"bmwi3_tailgate": {')
    w('    "information":{"authors":"bmwi3 project","name":"BMW i3 Rear Tailgate","value":800},')
    w('    "slotType":"bmwi3_tailgate",')
    w('    "flexbodies":[')
    w('        ["mesh","[group]:","nonFlexMaterials"],')
    w('        ["bmwi3_hatch",["bmwi3_tailgate"]],')
    w('        {"deformGroup":"tailgateglass_break","deformMaterialBase":"bmwi3_glass_hatch","deformMaterialDamaged":"bmwi3_glass_dmg"},')
    w('        ["bmwi3_hatchglass",["bmwi3_tailgate"],[]],')
    w('        {"deformGroup":"taillight_L_break","deformMaterialBase":"bmwi3_lamp_cover_RL","deformMaterialDamaged":"bmwi3_lamp_dmg"},')
    w('        ["bmwi3_glass_TL_L",["bmwi3_tailgate"],[]],')
    w('        {"deformGroup":"taillight_R_break","deformMaterialBase":"bmwi3_lamp_cover_RR","deformMaterialDamaged":"bmwi3_lamp_dmg"},')
    w('        ["bmwi3_glass_TL_R",["bmwi3_tailgate"],[]],')
    w('        {"deformGroup":""},')
    w('    ],')
    w('    "controller":[')
    w('        ["fileName"],')
    w('        ["advancedCouplerControl",{"name":"tailgateCoupler"}],')
    w('    ],')
    # forceCid1/forceCid2 pull along rear floor -> lower hatch edge for clean opening kick and closing latch.
    w('    "tailgateCoupler":{')
    w('        "couplerNodes":[')
    w('            ["cid1","cid2","autoCouplingStrength","autoCouplingRadius","autoCouplingLockRadius","autoCouplingSpeed","couplingStartRadius","breakGroup","forceCid1","forceCid2"],')
    w('            ["rb3","tg6",40000,0.02,0.006,0.25,0.14,"tailgate_latch","rc1","tg4"],')
    w('        ],')
    w('        "groupType":"autoCoupling",')
    w('        "attachSoundVolume":1,')
    w('        "detachSoundVolume":1,')
    w('        "soundNode:":["tg6"],')
    w('        "attachSoundEvent":"event:>Vehicle>Latches>Trunk>modern_05_close",')
    w('        "detachSoundEvent":"event:>Vehicle>Latches>Trunk>modern_02_open",')
    w('        "breakSoundEvent":"",')
    w('        "openForceMagnitude":45,')
    w('        "openForceDuration":0.35,')
    w('        "closeForceMagnitude":300,')
    w('        "closeForceDuration":1.4,')
    w('    },')
    t_sz = (0.24, 0.10, 0.08)
    tb = trigger_base_translation(NODES, 'tg4', 'tg4l', 'tg3', (0.0, 1.955, 0.960), t_sz)
    w('    "triggers2":[')
    w('        ["id","idRef:","idX:","idY:","type","size","baseRotation","rotation","translation","baseTranslation"],')
    w(f'        ["tailgate","tg4","tg4l","tg3","box",{{"x":{t_sz[0]:.3f},"y":{t_sz[1]:.3f},"z":{t_sz[2]:.3f}}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":0,"y":0,"z":0}},{{"x":{tb[0]:.4f},"y":{tb[1]:.4f},"z":{tb[2]:.4f}}},{{"color":[1,0.5,0,1]}}],')
    w('    ],')
    w('    "actionsEnabled":[')
    w('        ["id"],')
    w('        ["tailgate"],')
    w('    ],')
    w('    "triggerEventLinks2":[')
    w('        ["triggerId:triggers2","triggerInput","inputAction"],')
    w('        ["tailgate","action0","tailgate"],')
    w('    ],')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"nodeMaterial":"|NM_PLASTIC"},{"frictionCoef":0.5},')
    w('        {"collision":true},{"selfCollision":false},')
    w(f'        {{"group":"bmwi3_tailgate"}},{{"nodeWeight":{PANEL_NODE_KG}}},')
    for k in ('tg1l', 'tg1', 'tg1r', 'tg2l', 'tg2', 'tg2r', 'tg3l', 'tg3', 'tg3r', 'tg4l', 'tg4', 'tg4r'):
        w(f'        ["{k}",{fmt(NODES[k])}],')
    w('        {"collision":false},{"selfCollision":false},{"group":""},')
    w(f'        ["tg5",{fmt(NODES["tg5"])},{{"nodeWeight":{RIG_NODE_KG}}}],')
    w(f'        ["tg6",{fmt(NODES["tg6"])},{{"nodeWeight":{LATCH_NODE_KG}}}],')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')

    # Panel skin grid, diagonals, and longitudinal stiffness
    w('        {"beamSpring":320000,"beamDamp":75,"beamDeform":14000,"beamStrength":"FLT_MAX"},')
    rows = [('tg1l', 'tg1', 'tg1r'), ('tg2l', 'tg2', 'tg2r'), ('tg3l', 'tg3', 'tg3r'), ('tg4l', 'tg4', 'tg4r')]
    panel_edges = []
    for r in rows:
        panel_edges += [(r[0], r[1]), (r[1], r[2]), (r[0], r[2])]
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        for j in range(3):
            panel_edges.append((a[j], b[j]))
        panel_edges += [(a[0], b[1]), (a[1], b[0]), (a[1], b[2]), (a[2], b[1])]
    panel_edges += [('tg1l', 'tg3l'), ('tg1', 'tg3'), ('tg1r', 'tg3r'), ('tg2l', 'tg4l'), ('tg2', 'tg4'), ('tg2r', 'tg4r')]
    for a, b in panel_edges:
        w(f'        ["{a}","{b}"],')

    # Rigidifier and latch mount
    w('        {"beamSpring":260000,"beamDamp":75,"beamDeform":9000,"beamStrength":"FLT_MAX"},')
    for k in ('tg1l', 'tg1', 'tg1r', 'tg2l', 'tg2', 'tg2r', 'tg3l', 'tg3', 'tg3r', 'tg4l', 'tg4', 'tg4r'):
        w(f'        ["tg5","{k}"],')
    for k in ('tg4', 'tg4l', 'tg4r', 'tg3', 'tg5'):
        w(f'        ["tg6","{k}"],')

    # Breakable tailgate rear window glass & left/right/CHMSL taillight deform triggers
    w('        {"disableMeshBreaking":true,"disableTriangleBreaking":true},')
    w('        {"beamSpring":240000,"beamDamp":25,"beamDeform":1400,"beamStrength":2800,"deformLimitExpansion":1.05},')
    w('        {"deformGroup":"tailgateglass_break","deformationTriggerRatio":0.005,"deformSound":"event:>Destruction>Vehicle>Glass>glassbreaksound10","deformVolume":0.7},')
    for a, b in (('tg1l', 'tg3r'), ('tg1r', 'tg3l'), ('tg1', 'tg3l'), ('tg1', 'tg3r')):
        w(f'        ["{a}","{b}"],')
    w('        {"beamSpring":140000,"beamDamp":20,"beamDeform":2000,"beamStrength":4200,"deformLimitExpansion":1.08},')
    w('        {"deformGroup":"taillight_L_break","deformationTriggerRatio":0.015,"deformSound":"event:>Destruction>Vehicle>Glass>glassbreaksound1","deformVolume":0.5},')
    for a, b in (('tg2l', 'tg4'), ('tg3l', 'tg4')):
        w(f'        ["{a}","{b}"],')
    w('        {"deformGroup":"taillight_R_break","deformationTriggerRatio":0.015,"deformSound":"event:>Destruction>Vehicle>Glass>glassbreaksound1","deformVolume":0.5},')
    for a, b in (('tg2r', 'tg4'), ('tg3r', 'tg4')):
        w(f'        ["{a}","{b}"],')
    w('        {"deformGroup":"chmsl_break","deformationTriggerRatio":0.02,"deformSound":"event:>Destruction>Vehicle>Glass>glassbreaksound1","deformVolume":0.4},')
    w('        ["tg1l","tg2r"],')
    w('        ["tg1r","tg2l"],')
    w('        {"disableMeshBreaking":false,"disableTriangleBreaking":false,"deformLimitExpansion":"","deformGroup":"","deformationTriggerRatio":"","deformSound":"","deformVolume":""},')

    # Top roof hinges: ONLY tg1l and tg1r connect to chassis via |NORMAL beams
    w('        {"beamSpring":320000,"beamDamp":85,"beamDeform":22000,"beamStrength":85000},')
    w('        {"breakGroup":"tailgatehinge_L"},')
    for b in ('r6l', 'r7l', 'r5l', 'dp1l', 'r5', 'rt2l'):
        w(f'        ["tg1l","{b}"],')
    w('        {"breakGroup":"tailgatehinge_R"},')
    for b in ('r6r', 'r7r', 'r5r', 'dp1r', 'r5', 'rt2r'):
        w(f'        ["tg1r","{b}"],')
    w('        {"breakGroup":""},')

    # Gas struts (limitSpring=0 so precompression never triggers hard limits) anchored on rear shock towers rt2l/rt2r
    _, _, r_strut = strut_ratio(NODES['tg3l'], BODY_NODES['rt2l'], 82.0)
    w('        {"beamType":"|BOUNDED","beamLongBound":1.0,"beamShortBound":1.0,"beamLimitSpring":0,"beamLimitDamp":0},')
    w(f'        {{"beamPrecompression":{r_strut * 1.28:.3f},"beamSpring":210,"beamDamp":90,"beamDeform":8000,"beamStrength":35000}},')
    w('        {"breakGroup":"tailgatehinge_L"},')
    w('        ["tg3l","rt2l"],')
    w('        {"breakGroup":"tailgatehinge_R"},')
    w('        ["tg3r","rt2r"],')
    # Separate open-angle limiter (beamPrecompression=1.0 so 0 force until 82 deg)
    _, _, r_lim = strut_ratio(NODES['tg4l'], BODY_NODES['rt2l'], 82.0)
    w(f'        {{"beamPrecompression":1.0,"beamLongBound":{r_lim - 1.0:.3f},"beamShortBound":0.95}},')
    w('        {"beamSpring":0,"beamDamp":0,"beamLimitSpring":8000,"beamLimitDamp":240,"beamDeform":12000,"beamStrength":45000},')
    w('        {"breakGroup":"tailgatehinge_L"},')
    w('        ["tg4l","rt2l",{"boundZone":0.06}],')
    w('        {"breakGroup":"tailgatehinge_R"},')
    w('        ["tg4r","rt2r",{"boundZone":0.06}],')
    w('        {"breakGroup":""},')

    # Stiff inward |SUPPORT jamb stops (zero force when opening outward; prevents tailgate folding inside cabin in rear crashes)
    w('        {"beamType":"|SUPPORT","beamLongBound":8,"beamShortBound":1.0,"beamPrecompression":0.985},')
    w('        {"beamSpring":380000,"beamDamp":55,"beamDeform":18000,"beamStrength":250000},')
    for a, b in (
        ('tg4l', 'ru2l'), ('tg4r', 'ru2r'), ('tg4l', 'ru1l'), ('tg4r', 'ru1r'),
        ('tg4', 'bh1'), ('tg4l', 'rs2l'), ('tg4r', 'rs2r'),
        ('tg3l', 'rt1l'), ('tg3r', 'rt1r'), ('tg3l', 'bh1l'), ('tg3r', 'bh1r'), ('tg3', 'bh1'),
        ('tg2l', 'r5l'), ('tg2r', 'r5r'), ('tg2', 'r5'),
    ):
        w(f'        ["{a}","{b}"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('    ],')
    w('    "triangles":[')
    w('        ["id1:","id2:","id3:"],')
    w('        {"groundModel":"plastic"},{"dragCoef":11,"liftCoef":5},{"group":"bmwi3_tailgate"},')
    # Top hinge-pocket spoiler row stays NONCOLLIDABLE so it never snags roof nodes r6/r6l/r6r while rotating.
    w('        {"triangleType":"NONCOLLIDABLE"},')
    a, b = rows[0], rows[1]
    for j in range(2):
        w(f'        ["{a[j]}","{b[j]}","{b[j+1]}"],')
        w(f'        ["{a[j]}","{b[j+1]}","{a[j+1]}"],')
    w('        {"triangleType":"NORMALTYPE"},')
    for i in range(1, len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        for j in range(2):
            w(f'        ["{a[j]}","{b[j]}","{b[j+1]}"],')
            w(f'        ["{a[j]}","{b[j+1]}","{a[j+1]}"],')
    w('        {"group":""},')
    w('    ],')
    w('},')
    w('}')

    open(os.path.join(OUT, 'bmwi3_tailgate.jbeam'), 'w').write('\n'.join(L) + '\n')
    bud_path = os.path.join(OUT, 'mass_budget.json')
    bud = json.load(open(bud_path))
    bud['extra']['tailgate'] = mass_acc
    json.dump(bud, open(bud_path, 'w'), indent=1)
    print(f"Generated bmwi3_tailgate.jbeam: {len(NODES)} nodes, {mass_acc['mass']:.1f} kg, strut={r_strut:.3f}, lim@82deg={r_lim:.3f}.")


if __name__ == '__main__':
    main()
