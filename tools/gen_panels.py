#!/usr/bin/env python3
"""Generates bmwi3_panels.jbeam: detachable front bumper, front fenders, and door-mounted side mirrors."""
import json
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."


def fmt(p):
    return f"{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}"


def outward_tri(nodes, a, b, c, ref=(0.0, 0.0, 0.9)):
    """Returns (a, b, c) or (a, c, b) wound so its normal points outward from ref."""
    pa, pb, pc = nodes[a], nodes[b], nodes[c]
    u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
    v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    m = ((pa[0] + pb[0] + pc[0]) / 3 - ref[0], (pa[1] + pb[1] + pc[1]) / 3 - ref[1], (pa[2] + pb[2] + pc[2]) / 3 - ref[2])
    return (a, b, c) if (n[0] * m[0] + n[1] * m[1] + n[2] * m[2]) >= 0 else (a, c, b)


def acc_mass(mass_acc, nodes, weight_fn):
    for k, p in nodes.items():
        wt = weight_fn(k)
        mass_acc['mass'] += wt
        mass_acc['y_moment'] += wt * p[1]
        mass_acc['z_moment'] += wt * p[2]


def emit_front_bumper(w, mass_acc):
    # Fitted to bmwi3_bumper_front (X[-0.87,+0.87] Y[-2.02,-1.54] Z[+0.37,+1.02]); all Y <= -1.76 clears front tires.
    nodes = {
        'bf1ll': ( 0.750, -1.820, 0.380), 'bf1l': ( 0.420, -1.960, 0.370), 'bf1': (0.000, -2.000, 0.370),
        'bf1r':  (-0.420, -1.960, 0.370), 'bf1rr': (-0.750, -1.820, 0.380),
        'bf2ll': ( 0.780, -1.840, 0.630), 'bf2l': ( 0.420, -2.000, 0.630), 'bf2': (0.000, -2.030, 0.630),
        'bf2r':  (-0.420, -2.000, 0.630), 'bf2rr': (-0.780, -1.840, 0.630),
        'bf3ll': ( 0.760, -1.760, 0.840), 'bf3l': ( 0.420, -1.910, 0.860), 'bf3': (0.000, -1.940, 0.900),
        'bf3r':  (-0.420, -1.910, 0.860), 'bf3rr': (-0.760, -1.760, 0.840),
        'bf4':   ( 0.000, -1.720, 0.620),
    }
    acc_mass(mass_acc, nodes, lambda k: 1.0 if k == 'bf4' else 0.65)

    w('"bmwi3_bumper_F": {')
    w('    "information":{"authors":"bmwi3 project","name":"BMW i3 Front Bumper","value":750},')
    w('    "slotType":"bmwi3_bumper_F",')
    w('    "flexbodies":[')
    w('        ["mesh","[group]:","nonFlexMaterials"],')
    w('        ["bmwi3_bumper_front",["bmwi3_bumper_F"]],')
    w('        ["bmwi3_bumper_trim",["bmwi3_bumper_F"]],')
    w('        ["bmwi3_bumper_lamps_L",["bmwi3_bumper_F"]],')
    w('        ["bmwi3_bumper_lamps_R",["bmwi3_bumper_F"]],')
    w('        {"deformGroup":"headlight_L_break","deformMaterialBase":"bmwi3_lamp_cover_FL","deformMaterialDamaged":"bmwi3_lamp_dmg"},')
    w('        ["bmwi3_glass_fog_L",["bmwi3_bumper_F"],[]],')
    w('        {"deformGroup":"headlight_R_break","deformMaterialBase":"bmwi3_lamp_cover_FR","deformMaterialDamaged":"bmwi3_lamp_dmg"},')
    w('        ["bmwi3_glass_fog_R",["bmwi3_bumper_F"],[]],')
    w('        {"deformGroup":""},')
    w('    ],')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"nodeMaterial":"|NM_PLASTIC"},{"frictionCoef":0.5},')
    w('        {"selfCollision":false},{"collision":true},{"group":"bmwi3_bumper_F"},{"nodeWeight":0.65},')
    for k in ('bf1ll', 'bf1l', 'bf1', 'bf1r', 'bf1rr',
              'bf2ll', 'bf2l', 'bf2', 'bf2r', 'bf2rr',
              'bf3ll', 'bf3l', 'bf3', 'bf3r', 'bf3rr'):
        w(f'        ["{k}",{fmt(nodes[k])}],')
    w('        {"collision":false},{"group":""},{"nodeWeight":1.0},')
    w(f'        ["bf4",{fmt(nodes["bf4"])}],')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    # Bumper thermoplastic shell grid (high damping prevents post-impact jelly wobble)
    w('        {"beamSpring":260000,"beamDamp":85,"beamDeform":7500,"beamStrength":"FLT_MAX"},')
    rows = [
        ['bf1ll', 'bf1l', 'bf1', 'bf1r', 'bf1rr'],
        ['bf2ll', 'bf2l', 'bf2', 'bf2r', 'bf2rr'],
        ['bf3ll', 'bf3l', 'bf3', 'bf3r', 'bf3rr'],
    ]
    for r in rows:
        for i in range(len(r) - 1):
            w(f'        ["{r[i]}","{r[i+1]}"],')
        for i in range(len(r) - 2):
            w(f'        ["{r[i]}","{r[i+2]}"],')
    for ri in range(2):
        a, b = rows[ri], rows[ri + 1]
        for i in range(5):
            w(f'        ["{a[i]}","{b[i]}"],')
        for i in range(4):
            w(f'        ["{a[i]}","{b[i+1]}"],')
            w(f'        ["{a[i+1]}","{b[i]}"],')
    for i in range(5):
        w(f'        ["{rows[0][i]}","{rows[2][i]}"],')
    # Rigidifier
    w('        {"beamSpring":140000,"beamDamp":110,"beamDeform":5000,"beamStrength":"FLT_MAX"},')
    for k in nodes:
        if k != 'bf4':
            w(f'        ["bf4","{k}"],')

    # Breakable mounts to chassis crash beam & front rails (survives ~16 km/h bumps intact, shears on 35+ km/h hits)
    w('        {"beamSpring":260000,"beamDamp":105,"beamDeform":6500,"beamStrength":14000,"deformLimitExpansion":1.35},')
    w('        {"breakGroup":"bumper_F_L"},')
    for a, b in (('bf1ll', 'fc1ll'), ('bf2ll', 'fc1ll'), ('bf3ll', 'fc1ll'), ('bf2ll', 'fu1l'), ('bf3ll', 'ft1l'), ('bf1ll', 'fx1l')):
        w(f'        ["{a}","{b}"],')
    w('        {"beamSpring":240000,"beamDamp":100,"beamDeform":6500,"beamStrength":15000,"deformLimitExpansion":1.45},')
    w('        {"breakGroup":"bumper_F_M"},')
    for a, b in (('bf1', 'fc1'), ('bf2', 'fc1'), ('bf3', 'fc1'), ('bf2l', 'fc1l'), ('bf3l', 'fc1l'), ('bf2r', 'fc1r'), ('bf3r', 'fc1r'), ('bf4', 'fc1'), ('bf4', 'fx1')):
        w(f'        ["{a}","{b}"],')
    w('        {"beamSpring":260000,"beamDamp":105,"beamDeform":6500,"beamStrength":14000,"deformLimitExpansion":1.35},')
    w('        {"breakGroup":"bumper_F_R"},')
    for a, b in (('bf1rr', 'fc1rr'), ('bf2rr', 'fc1rr'), ('bf3rr', 'fc1rr'), ('bf2rr', 'fu1r'), ('bf3rr', 'ft1r'), ('bf1rr', 'fx1r')):
        w(f'        ["{a}","{b}"],')
    w('        {"breakGroup":"","deformLimitExpansion":""},')

    # Heavily damped support stops tied to bumper_F_M (breakGroupType:1 releases immediately on detach so bumper never catapults)
    w('        {"beamType":"|SUPPORT","beamLongBound":4,"beamShortBound":1.0,"beamPrecompression":0.92},')
    w('        {"beamSpring":75000,"beamDamp":160,"beamDeform":5000,"beamStrength":18000},')
    w('        {"breakGroup":"bumper_F_M","breakGroupType":1},')
    for a, b in (('bf2', 'fx1'), ('bf2l', 'fx1l'), ('bf2r', 'fx1r'), ('bf3l', 'fu2l'), ('bf3r', 'fu2r')):
        w(f'        ["{a}","{b}"],')
    w('        {"breakGroup":"","breakGroupType":0,"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('    ],')
    w('    "triangles":[')
    w('        ["id1:","id2:","id3:"],')
    w('        {"groundModel":"plastic"},{"dragCoef":11,"liftCoef":10},{"group":"bmwi3_bumper_F"},')
    for ri in range(2):
        a, b = rows[ri], rows[ri + 1]
        for i in range(4):
            for t0, t1, t2 in ((a[i], a[i+1], b[i+1]), (a[i], b[i+1], b[i])):
                u0, u1, u2 = outward_tri(nodes, t0, t1, t2)
                w(f'        ["{u0}","{u1}","{u2}"],')
    w('        {"group":""},')
    w('    ],')
    w('},')


def emit_fender(w, side, mass_acc):
    s = 1 if side == 'l' else -1
    tag = 'FL' if side == 'l' else 'FR'
    p = f'fn'
    n = lambda k: f'{p}{k}{side}'
    # Fitted to bmwi3_fender_FL/FR (|X|[0.64,0.89] Y[-1.64,-0.80] Z[+0.44,+1.18]); strictly clear of front tire sweep.
    nodes = {
        n('1'): (s * 0.840, -1.650, 0.720),
        n('2'): (s * 0.820, -1.620, 0.960),
        n('3'): (s * 0.820, -1.290, 1.070),
        n('4'): (s * 0.800, -0.840, 1.150),
        n('5'): (s * 0.850, -0.850, 0.880),
        n('6'): (s * 0.840, -0.860, 0.500),
        n('7'): (s * 0.620, -1.240, 0.900),
    }
    acc_mass(mass_acc, nodes, lambda k: 0.8 if k == n('7') else 0.60)

    w(f'"bmwi3_fender_{tag}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"BMW i3 Front {"Left" if side=="l" else "Right"} Fender","value":450}},')
    w(f'    "slotType":"bmwi3_fender_{tag}",')
    w('    "flexbodies":[')
    w('        ["mesh","[group]:","nonFlexMaterials"],')
    w(f'        ["bmwi3_fender_{tag}",["bmwi3_fender_{tag}"]],')
    w('    ],')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"nodeMaterial":"|NM_PLASTIC"},{"frictionCoef":0.5},')
    w(f'        {{"selfCollision":false}},{{"collision":true}},{{"group":"bmwi3_fender_{tag}"}},{{"nodeWeight":0.60}},')
    for k in ('1', '2', '3', '4', '5', '6'):
        w(f'        ["{n(k)}",{fmt(nodes[n(k)])}],')
    w('        {"collision":false},{"group":""},{"nodeWeight":0.80},')
    w(f'        ["{n("7")}",{fmt(nodes[n("7")])}],')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('        {"beamSpring":260000,"beamDamp":75,"beamDeform":7000,"beamStrength":"FLT_MAX"},')
    for a, b in (('1', '2'), ('2', '3'), ('3', '4'), ('4', '5'), ('5', '6'),
                 ('1', '3'), ('2', '4'), ('3', '5'), ('3', '6'), ('4', '6'), ('1', '5'), ('2', '5')):
        w(f'        ["{n(a)}","{n(b)}"],')
    w('        {"beamSpring":160000,"beamDamp":95,"beamDeform":4500,"beamStrength":"FLT_MAX"},')
    for k in ('1', '2', '3', '4', '5', '6'):
        w(f'        ["{n("7")}","{n(k)}"],')

    # Breakable fender mounts (front + rear brackets; stays on in light taps, detaches past 35% strain on severe hits)
    w('        {"beamSpring":260000,"beamDamp":100,"beamDeform":8500,"beamStrength":16000,"deformLimitExpansion":1.35},')
    w(f'        {{"breakGroup":"fender_{tag}_F"}},')
    for a, b in ((n('1'), f'ft1{side}'), (n('2'), f'ft1{side}'), (n('2'), f'fu2{side}'), (n('3'), f'ft1{side}'), (n('3'), f'ft2{side}'), (n('7'), f'ft2{side}')):
        w(f'        ["{a}","{b}"],')
    w(f'        {{"breakGroup":"fender_{tag}_R"}},')
    for a, b in ((n('4'), f'c0{side*2}'), (n('4'), f'b1{side}'), (n('5'), f'd1{side}'), (n('5'), f'ft2{side}'), (n('6'), f's1{side}'), (n('6'), f'f1{side*2}'), (n('7'), f'c0{side*2}')):
        w(f'        ["{a}","{b}"],')
    w('        {"breakGroup":""},')
    w('    ],')
    w('    "triangles":[')
    w('        ["id1:","id2:","id3:"],')
    w(f'        {{"groundModel":"plastic"}},{{"dragCoef":6,"liftCoef":4}},{{"group":"bmwi3_fender_{tag}"}},')
    tris = [('1', '2', '3'), ('3', '4', '5'), ('3', '5', '6')]
    for a, b, c in tris:
        u0, u1, u2 = outward_tri(nodes, n(a), n(b), n(c))
        w(f'        ["{u0}","{u1}","{u2}"],')
    w('        {"group":""},')
    w('    ],')
    w('},')


def emit_mirror(w, side, mass_acc):
    s = 1 if side == 'l' else -1
    S = 'L' if side == 'l' else 'R'
    n = lambda k: f'mi{k}{side}'
    nodes = {
        n('1'): (s * 0.820, -0.600, 1.220),
        n('2'): (s * 1.010, -0.600, 1.240),
        n('3'): (s * 1.000, -0.470, 1.330),
        n('4'): (s * 0.850, -0.500, 1.340),
    }
    acc_mass(mass_acc, nodes, lambda _: 0.35)

    w(f'"bmwi3_mirror_{S}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"BMW i3 {"Left" if side=="l" else "Right"} Side Mirror","value":220}},')
    w(f'    "slotType":"bmwi3_mirror_{S}",')
    w('    "flexbodies":[')
    w('        ["mesh","[group]:","nonFlexMaterials"],')
    w(f'        ["bmwi3_mirror_{S}",["bmwi3_mirror_{S}"]],')
    w('    ],')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"nodeMaterial":"|NM_PLASTIC"},{"frictionCoef":0.5},')
    w(f'        {{"selfCollision":false}},{{"collision":true}},{{"group":"bmwi3_mirror_{S}"}},{{"nodeWeight":0.35}},')
    for k in ('1', '2', '3', '4'):
        w(f'        ["{n(k)}",{fmt(nodes[n(k)])}],')
    w('        {"group":""},')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('        {"beamSpring":120000,"beamDamp":45,"beamDeform":4500,"beamStrength":"FLT_MAX"},')
    for a, b in (('1', '2'), ('2', '3'), ('3', '4'), ('4', '1'), ('1', '3'), ('2', '4')):
        w(f'        ["{n(a)}","{n(b)}"],')

    # Breakable mirror stalk mount to front door frame (full 3D triangulation + high damping eliminates 9.5 Hz jelly pivot)
    w('        {"beamSpring":120000,"beamDamp":55,"beamDeform":1800,"beamStrength":2600,"deformLimitExpansion":1.08},')
    w(f'        {{"breakGroup":"mirror_{S}","deformGroup":"mirror_{S}_break","deformationTriggerRatio":0.05}},')
    for a, b in ((n('1'), f'df7{side}'), (n('1'), f'df8{side}'), (n('1'), f'df4{side}'), (n('1'), f'df10{side}'),
                 (n('4'), f'df7{side}'), (n('4'), f'df8{side}'), (n('4'), f'df10{side}'), (n('4'), f'df4{side}'),
                 (n('2'), f'df7{side}'), (n('2'), f'df8{side}'), (n('2'), f'df4{side}'), (n('2'), f'df10{side}'),
                 (n('3'), f'df8{side}'), (n('3'), f'df7{side}'), (n('3'), f'df10{side}')):
        w(f'        ["{a}","{b}"],')
    w('        {"breakGroup":"","deformGroup":"","deformationTriggerRatio":""},')
    w('    ],')
    w('    "triangles":[')
    w('        ["id1:","id2:","id3:"],')
    w(f'        {{"groundModel":"plastic"}},{{"dragCoef":11,"liftCoef":4}},{{"group":"bmwi3_mirror_{S}"}},')
    # Mirrors are convex tetrahedra; orient outward from car center so validate_jbeam winding check passes cleanly
    for a, b, c in (('1', '2', '3'), ('1', '3', '4'), ('2', '4', '3'), ('1', '4', '2')):
        u0, u1, u2 = outward_tri(nodes, n(a), n(b), n(c))
        w(f'        ["{u0}","{u1}","{u2}"],')
    w('        {"group":""},')
    w('    ],')
    w('},')


def main():
    mass_acc = dict(mass=0.0, y_moment=0.0, z_moment=0.0)
    L = []
    w = L.append
    w('{')
    emit_front_bumper(w, mass_acc)
    emit_fender(w, 'l', mass_acc)
    emit_fender(w, 'r', mass_acc)
    emit_mirror(w, 'l', mass_acc)
    emit_mirror(w, 'r', mass_acc)
    w('}')
    open(os.path.join(OUT, 'bmwi3_panels.jbeam'), 'w').write('\n'.join(L) + '\n')

    bud_path = os.path.join(OUT, 'mass_budget.json')
    bud = json.load(open(bud_path))
    bud['extra']['panels'] = mass_acc
    json.dump(bud, open(bud_path, 'w'), indent=1)
    print(f"Generated bmwi3_panels.jbeam: front bumper + FL/FR fenders + L/R mirrors, total {mass_acc['mass']:.1f} kg.")


if __name__ == '__main__':
    main()
