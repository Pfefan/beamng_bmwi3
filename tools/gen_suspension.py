#!/usr/bin/env python3
"""Generates bmwi3_suspension_F.jbeam, bmwi3_suspension_R.jbeam, and mass_budget.json."""
import sys, json, math
import numpy as np
from scipy.optimize import least_squares, brentq, minimize
from scipy.spatial.transform import Rotation as Rot
from bmwi3_params import *
from bmwi3_structure import NODES as BODY_NODES, anchors

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
CG_Z_TARGET = 0.55
STEER_SIGN = -1
FFB_COEF = 12.0  # scales with 7.5 MN/m hydro spring (BeamNG FFB reads hydro displacement F/k)
G = 9.81
V = lambda *a: np.array(a, float)

WHEEL_HUB_KG, WHEEL_TIRE_KG = 9.2, 7.5
NW = dict(ax=4.0, kb=5.0, ku=4.0, ks=3.0, kc=4.0, mount=3.0, tower=8.0, sb=5.0)
KS_KN, KS_ARM, KS_ANCH = 5.0e6, 5.0e6, 3.5e6
ANCHOR_DEFORM = 45000
DAMP_FAST, DAMP_REBOUND, DAMP_REBOUND_FAST, DAMP_VSPLIT, DAMP_CUTOFF_HZ = 0.54, 2.00, 0.95, 0.09, 500
SWAYBAR_SPRING_F, SWAYBAR_SPRING_F_SPORT, SWAYBAR_SPRING_R, SWAYBAR_LEVER, SWAYBAR_NODE_KG = 4000, 5200, 1200, 0.185, 2.5
STATIC_CAMBER_F, STATIC_CAMBER_R = -0.5, -1.6
STATIC_TOE_IN_F, STATIC_TOE_IN_R = 0.08, 0.13  # deg per wheel (+0.16 F / +0.26 R total toe-in)

KN = ['ax_in', 'ax_out', 'kb', 'ku', 'ks', 'kc']
WHEELDATA_VARIANTS = [
    ('',             dict(front=True,  tire='ep500',    vis='431', width=0.155, hub_w=0.127, r_width=0.175, r_hub_w=0.140, label='19-inch Ecopia EP500 Staggered (155/175)')),
    ('_155',         dict(front=False, tire='ep500',    vis='427', width=0.155, hub_w=0.127, r_width=0.155, r_hub_w=0.127, label='19-inch Ecopia EP500 Square (155/70R19)')),
    ('_winter',      dict(front=True,  tire='winter',   vis='427', width=0.155, hub_w=0.127, r_width=0.155, r_hub_w=0.127, label='19-inch M+S Blizzak LM-500 Winter (ET43)')),
    ('_winter_et28', dict(front=True,  tire='winter',   vis='427', width=0.155, hub_w=0.127, r_width=0.155, r_hub_w=0.127,
                          offset_f=0.015, offset_r=0.015, label='19-inch M+S Blizzak LM-500 Winter (ET28 Wide-Arch)')),
    ('_20_sport',    dict(front=True,  tire='sport_20', vis='431', width=0.175, hub_w=0.140, r_width=0.195, r_hub_w=0.152,
                          radius_f=0.3503, radius_r=0.3515, rim_r=0.2540, tire_kg_f=7.7, tire_kg_r=9.5, hub_kg_f=10.0, hub_kg_r=10.4,
                          offset_f=0.010, offset_r=0.004, label='20-inch Style 431 Staggered (175/195, ET33/39)')),
]

def mirror(p): return V(-p[0], p[1], p[2])
def fmt(v): return f"{v:.4f}"

def design(axle, ks_dy=0.140):
    F = axle == 'F'
    y0 = Y_F if F else Y_R
    hx = (TRACK_F if F else TRACK_R) / 2
    hw = 0.08
    # Spawn hub axis purely horizontal so .dae wheel flexbodies bind coaxially (zero spin wobble);
    # factory static camber & toe-in are applied post-spawn via beamPrecompression on arms/links.
    ax_dir = V(1.0, 0.0, 0.0)
    ax_c = V(hx, y0, HUB_Z)
    return dict(
        F=F, y0=y0, hx=hx,
        ax_in=ax_c - hw * ax_dir,
        ax_out=ax_c + hw * ax_dir,
        ax_c=ax_c,
        kb=V(hx - 0.050, y0 - (0.010 if F else 0.0), HUB_Z - 0.200),
        ku=V(hx - 0.110, y0 + (0.035 if F else 0.0), HUB_Z + 0.200),
        ks=V(hx - 0.065, y0 + ks_dy, HUB_Z - 0.060),
        kc=V(hx - 0.040, y0 - 0.165, HUB_Z),
        mlf=V(0.42, y0 - 0.30, GROUND_Z + 0.16),
        mlr=V(0.42, y0 + 0.28, GROUND_Z + 0.16),
        muf=V(0.40, y0 - 0.20, HUB_Z + 0.18),
        mur=V(0.40, y0 + 0.20, HUB_Z + 0.18),
        sb=V(hx - 0.165, y0, GROUND_Z + 0.300),  # raised above arm plane to avoid a soft vertical mechanism
        st=V(0.50, y0, GROUND_Z + 0.92),
        rk=V(0.20, y0 + 0.140, HUB_Z - 0.080),
    )

def alignment_precomp(d):
    """Exact beamPrecompression ratios to pull a straight-spawned knuckle to factory camber & toe-in."""
    F = d['F']
    camb = math.radians(STATIC_CAMBER_F if F else STATIC_CAMBER_R)
    toe = math.radians(STATIC_TOE_IN_F if F else STATIC_TOE_IN_R)
    R = Rot.from_rotvec(V(0.0, 0.0, toe)) * Rot.from_rotvec(V(0.0, camb, 0.0))
    piv = d['kb']
    rot = lambda k: R.apply(d[k] - piv) + piv
    ku, ks, kc = rot('ku'), rot('ks'), rot('kc')
    pc = {
        'muf': float(np.linalg.norm(ku - d['muf']) / np.linalg.norm(d['ku'] - d['muf'])),
        'mur': float(np.linalg.norm(ku - d['mur']) / np.linalg.norm(d['ku'] - d['mur'])),
        'rk':  float(np.linalg.norm(ks - d['rk'])  / np.linalg.norm(d['ks'] - d['rk'])),
    }
    if not F:
        pc['rkf'] = float(np.linalg.norm(kc - d['rkf']) / np.linalg.norm(d['kc'] - d['rkf']))
    return pc

def solve_knuckle(d, dz, rk=None):
    rk = d['rk'] if rk is None else rk
    P0 = {k: d[k] for k in KN}
    pivot = d['ax_c']
    def pose(x):
        R = Rot.from_rotvec(x[:3])
        t = x[3:]
        return {k: R.apply(P0[k] - pivot) + pivot + t for k in KN}
    def res(x):
        P = pose(x)
        return [
            np.linalg.norm(P['kb'] - d['mlf']) - np.linalg.norm(d['kb'] - d['mlf']),
            np.linalg.norm(P['kb'] - d['mlr']) - np.linalg.norm(d['kb'] - d['mlr']),
            np.linalg.norm(P['ku'] - d['muf']) - np.linalg.norm(d['ku'] - d['muf']),
            np.linalg.norm(P['ku'] - d['mur']) - np.linalg.norm(d['ku'] - d['mur']),
            np.linalg.norm(P['ks'] - rk) - np.linalg.norm(d['ks'] - rk),
            (pivot + x[3:])[2] - (pivot[2] + dz),
        ]
    s = least_squares(res, np.zeros(6), xtol=1e-14, ftol=1e-14)
    return pose(s.x), s

def lower_arm_angle(d, kb_new):
    a = d['mlr'] - d['mlf']
    a /= np.linalg.norm(a)
    perp = lambda p: (p - d['mlf']) - np.dot(p - d['mlf'], a) * a
    v0, v1 = perp(d['kb']), perp(kb_new)
    return math.atan2(np.dot(np.cross(v0, v1), a), np.dot(v0, v1)), a

def sweep(d, dzs=(-0.08, -0.04, 0.0, 0.04, 0.08)):
    out = []
    L0 = np.linalg.norm(d['sb'] - d['st'])
    for dz in dzs:
        P, s = solve_knuckle(d, dz)
        axis = P['ax_out'] - P['ax_in']
        toe = math.degrees(math.atan2(axis[1], axis[0]))
        camber = -math.degrees(math.atan2(axis[2], axis[0]))
        ang, a = lower_arm_angle(d, P['kb'])
        sb = Rot.from_rotvec(a * ang).apply(d['sb'] - d['mlf']) + d['mlf']
        out.append(dict(dz=dz, toe=toe, camber=camber, dL=np.linalg.norm(sb - d['st']) - L0, ok=bool(s.cost < 1e-12)))
    return out

def optimise_rk(d):
    ax0 = d['ax_out'] - d['ax_in']
    toe0 = math.degrees(math.atan2(ax0[1], ax0[0]))
    def f(p):
        dd = dict(d, rk=V(*p))
        t = []
        for dz in (-0.08, -0.04, 0.04, 0.08):
            P = solve_knuckle(dd, dz)[0]
            ax = P['ax_out'] - P['ax_in']
            t.append(math.degrees(math.atan2(ax[1], ax[0])) - toe0)
        return float(np.sum(np.square(t)))
    ky = d['ks'][1]
    bnds = [(0.10, 0.35), (ky - 0.08, ky + 0.08), (HUB_Z - 0.22, HUB_Z + 0.05)]
    best = None
    for x0 in (0.15, 0.25, 0.33):
        r = minimize(f, [x0, ky, HUB_Z - 0.08], method='Nelder-Mead', bounds=bnds, options=dict(xatol=1e-4, fatol=1e-6, maxiter=600))
        if best is None or r.fun < best.fun: best = r
    d['rk'] = V(*best.x)
    return best.fun

def optimise_rkf(d):
    """Find a rear forward-link inner mount rkf whose distance to kc stays constant over +-80 mm travel."""
    poses = [solve_knuckle(d, dz)[0]['kc'] for dz in (-0.08, -0.04, 0.0, 0.04, 0.08)]
    kc0 = d['kc']
    def f(p):
        q = V(*p)
        L0 = np.linalg.norm(kc0 - q)
        return float(sum((np.linalg.norm(pt - q) - L0) ** 2 for pt in poses))
    ky = kc0[1]
    bnds = [(0.20, 0.42), (ky - 0.06, ky + 0.06), (HUB_Z - 0.15, HUB_Z + 0.15)]
    best = None
    for x0 in (0.25, 0.35, 0.40):
        r = minimize(f, [x0, ky, HUB_Z], method='Nelder-Mead', bounds=bnds, options=dict(xatol=1e-4, fatol=1e-8, maxiter=800))
        if best is None or r.fun < best.fun: best = r
    d['rkf'] = V(*best.x)
    return math.sqrt(best.fun / len(poses))

def steer_geometry(d, dL_over_L):
    axis = d['ku'] - d['kb']
    axis /= np.linalg.norm(axis)
    L0 = np.linalg.norm(d['ks'] - d['rk'])
    def rod(delta):
        ks = Rot.from_rotvec(axis * math.radians(delta)).apply(d['ks'] - d['kb']) + d['kb']
        return np.linalg.norm(ks - d['rk']) / L0 - 1
    delta = brentq(lambda x: rod(x) - dL_over_L, -60, 60)
    a = Rot.from_rotvec(axis * math.radians(delta)).apply(d['ax_out'] - d['ax_in'])
    return math.degrees(math.atan2(a[1], a[0])), delta

def build_axle(axle):
    F = axle == 'F'
    TARGET_OUTER = 34.8
    if F:
        cands = []
        for dy in (0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.22):
            dd = design(axle, dy)
            bump = optimise_rk(dd)
            try:
                f = brentq(lambda x: -steer_geometry(dd, x)[0] - TARGET_OUTER, 0.001, 0.35)
                outer = -steer_geometry(dd, f)[0]
                inner = steer_geometry(dd, -f)[0]
            except ValueError:
                continue
            ack = 100 * (1 / math.tan(math.radians(outer)) - 1 / math.tan(math.radians(inner))) / (TRACK_F / WB)
            cands.append((abs(ack - 70) + 3 * bump, dy, ack, bump, f))
        if not cands: raise SystemExit('no feasible steering arm length found')
        cands.sort()
        d = design(axle, cands[0][1])
        bump = optimise_rk(d)
        d['ks_dy_choice'] = cands[0][1]
        d['ks_candidates'] = cands
    else:
        d = design(axle)
        bump = optimise_rk(d)
        d['rkf_err'] = optimise_rkf(d)

    k = sweep(d)
    dz = np.array([r['dz'] for r in k])
    dL = np.array([r['dL'] for r in k])
    MRa = abs(float(np.polyfit(dz, dL, 1)[0]))
    corner = M_TARGET * (FRONT_FRAC if F else 1 - FRONT_FRAC) / 2
    unsprung = WHEEL_HUB_KG + WHEEL_TIRE_KG + 2 * NW['ax'] + NW['kb'] + NW['ku'] + NW['ks'] + NW['kc'] + NW['sb'] + 0.5 * (4 if F else 5) * NW['mount']
    sprung = corner - unsprung
    fr = 1.30 if F else 1.50
    zeta = 0.32
    kw = sprung * (2 * math.pi * fr) ** 2
    cw = 2 * zeta * math.sqrt(kw * sprung)
    ks_s, cs_s = kw / MRa ** 2, cw / MRa ** 2
    pre = (sprung * G / MRa) / ks_s
    d.update(MR=MRa, kw=kw, cw=cw, k_spring=ks_s, c_spring=cs_s, preload_range=pre, sprung=sprung, unsprung=unsprung, bump_obj=bump, sweep=k, align_pc=alignment_precomp(d))

    if F:
        f = brentq(lambda x: -steer_geometry(d, x)[0] - TARGET_OUTER, 0.001, 0.35)
        outer = -steer_geometry(d, f)[0]
        inner = steer_geometry(d, -f)[0]
        s10_out = -steer_geometry(d, 0.1 * f)[0]
        s10_in = steer_geometry(d, -0.1 * f)[0]
        on_center_full = 10.0 * 0.5 * (s10_out + s10_in)
        wheel_lock = round(on_center_full * 14.0 / 10) * 10
        ratio_center = wheel_lock / on_center_full
        r_c_outer = WB / math.tan(math.radians(outer)) - TRACK_F / 2
        r_c_inner = WB / math.tan(math.radians(inner)) + TRACK_F / 2
        r_c_avg = 0.5 * (r_c_outer + r_c_inner)
        turn_d_outer = 2 * (math.hypot(r_c_outer + TRACK_F / 2, WB) + 0.155 / 2)
        turn_d_avg = 2 * (math.hypot(r_c_avg + TRACK_F / 2, WB) + 0.155 / 2)
        ack_ideal = math.degrees(math.atan(WB / (WB / math.tan(math.radians(outer)) - TRACK_F)))
        d.update(
            steer_factor=f, steer_outer=outer, steer_inner=inner, ack_ideal_inner=ack_ideal,
            ack_pct=100 * (1 / math.tan(math.radians(outer)) - 1 / math.tan(math.radians(inner))) / (TRACK_F / WB),
            wheel_lock=wheel_lock, steer_ratio_center=ratio_center,
            turn_d_outer=turn_d_outer, turn_d_avg=turn_d_avg,
        )
    return d

def write_axle(d, axle):
    F = d['F']; p = 'f' if F else 'r'
    PN, WN = f"bmwi3_suspension_{axle}", f"bmwi3_wheeldata_{axle}"
    nodes, beams, names = [], [], {}
    for s_, sg in (('l', 1), ('r', -1)):
        nm = lambda base: f"{p}{base}{s_}"
        bases = ('kb', 'ku', 'ks', 'kc', 'mlf', 'mlr', 'muf', 'mur', 'sb', 'st', 'rk') + (() if F else ('rkf',))
        pos = {b: (d[b] if sg == 1 else mirror(d[b])) for b in bases}
        ain = d['ax_in'] if sg == 1 else mirror(d['ax_in'])
        aout = d['ax_out'] if sg == 1 else mirror(d['ax_out'])
        n_in, n_out = f"{p}w1{s_}", f"{p}w1{s_}{s_}"
        names[s_] = dict(n_in=n_in, n_out=n_out, **{b: nm(b) for b in bases})
        nodes += [
            (n_in, ain, NW['ax'], 'hub'), (n_out, aout, NW['ax'], 'hub'),
            (nm('kb'), pos['kb'], NW['kb'], 'hub'), (nm('ku'), pos['ku'], NW['ku'], 'hub'),
            (nm('ks'), pos['ks'], NW['ks'], 'hub'), (nm('kc'), pos['kc'], NW['kc'], 'hub'),
            (nm('sb'), pos['sb'], NW['sb'], 'arm'),
            (nm('mlf'), pos['mlf'], NW['mount'], 'mount'), (nm('mlr'), pos['mlr'], NW['mount'], 'mount'),
            (nm('muf'), pos['muf'], NW['mount'], 'mount'), (nm('mur'), pos['mur'], NW['mount'], 'mount'),
            (nm('st'), pos['st'], NW['tower'], 'mount'), (nm('rk'), pos['rk'], NW['mount'], 'mount'),
        ]
        if not F:
            nodes.append((nm('rkf'), pos['rkf'], NW['mount'], 'mount'))

    P = {n: q for n, q, w, g in nodes}
    mass = sum(w for _, _, w, _ in nodes)
    moment = sum(w * q[1] for _, q, w, _ in nodes)
    zmoment = sum(w * q[2] for _, q, w, _ in nodes)

    for s_ in ('l', 'r'):
        N = names[s_]; nm = lambda b: f"{p}{b}{s_}"
        kn = [N['n_in'], N['n_out'], N['kb'], N['ku'], N['ks'], N['kc']]
        for i in range(len(kn)):
            for j in range(i + 1, len(kn)):
                beams.append((kn[i], kn[j], 'knuckle'))
        beams += [
            (N['kb'], nm('mlf'), 'arm'), (N['kb'], nm('mlr'), 'arm'),
            (nm('sb'), nm('mlf'), 'arm'), (nm('sb'), nm('mlr'), 'arm'), (nm('sb'), N['kb'], 'arm'),
            (N['ku'], nm('muf'), 'arm'), (N['ku'], nm('mur'), 'arm'),
            (nm('sb'), nm('st'), 'spring'),
        ]
        if not F:
            beams.append((N['ks'], nm('rk'), 'arm'))
            beams.append((N['kc'], nm('rkf'), 'arm'))
        m_bases = ('mlf', 'mlr', 'muf', 'mur', 'st', 'rk') + (() if F else ('rkf',))
        for b in m_bases:
            for k_ in anchors(P[nm(b)]):
                beams.append((nm(b), k_, 'anchor'))

    L = []; w = L.append
    w('{')
    emit_suspension(w, d, axle, PN, WN, nodes, beams, names, sport=False)
    emit_suspension(w, d, axle, PN + '_sport', WN, nodes, beams, names, sport=True)
    for suffix, v in WHEELDATA_VARIANTS:
        if F and not v['front']: continue
        emit_wheeldata(w, d, axle, WN + suffix, names, v)
    emit_swaybar(w, d, axle, names, sport=False)
    if F:
        emit_swaybar(w, d, axle, names, sport=True)
    w('}')
    open(f"{OUT}/bmwi3_suspension_{axle}.jbeam", 'w').write("\n".join(L) + "\n")
    return dict(mass=mass, moment=moment, zmoment=zmoment, nodes=len(nodes), beams=len({tuple(sorted((a, b))) for a, b, _ in beams}))

def emit_suspension(w, d, axle, PN, WN, nodes, beams, names, sport=False):
    F = d['F']; p = 'f' if F else 'r'
    tag_name = ' Sport Suspension (0330, -10 mm)' if sport else ' Suspension'
    def_wheel = WN + '_20_sport' if sport else WN
    def_arb = f'bmwi3_swaybar_{axle}_sport' if (sport and F) else f'bmwi3_swaybar_{axle}'
    w(f'"{PN}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"BMW i3 {"Front" if F else "Rear"}{tag_name}","value":{1400 if sport else 1000}}},')
    w(f'    "slotType":"bmwi3_suspension_{axle}",')
    w('    "slots":[')
    w('        ["type","default","description"],')
    w(f'        ["{WN}","{def_wheel}","{"Front" if F else "Rear"} Wheels (hubs, tires, brakes)",{{"coreSlot":true}}],')
    w(f'        ["bmwi3_swaybar_{axle}","{def_arb}","{"Front" if F else "Rear"} Sway Bar"],')
    w('    ],')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"selfCollision":false},{"collision":false},{"nodeMaterial":"|NM_METAL"},{"frictionCoef":0.5},')
    cur = None
    for n, q, wt, g in nodes:
        grp = f"bmwi3_{g}_{axle}"
        if grp != cur:
            w(f'        {{"group":"{grp}"}},')
            cur = grp
        w(f'        ["{n}",{fmt(q[0])},{fmt(q[1])},{fmt(q[2])},{{"nodeWeight":{wt}}}],')
    w('        {"group":""},')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    base = '{"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},'
    w('        ' + base)
    sec = {
        'knuckle': (KS_KN, 100, 'FLT_MAX', 'FLT_MAX', None),
        'arm':     (KS_ARM, 250, 80000, 'FLT_MAX', 500),
        'anchor':  (KS_ANCH, 100, ANCHOR_DEFORM, 'FLT_MAX', None),
    }
    align_pc = d['align_pc']
    pc_map = {}
    for s_ in ('l', 'r'):
        N = names[s_]
        pc_map[tuple(sorted((N['ku'], N['muf'])))] = align_pc['muf']
        pc_map[tuple(sorted((N['ku'], N['mur'])))] = align_pc['mur']
        if not F:
            pc_map[tuple(sorted((N['ks'], N['rk'])))] = align_pc['rk']
            pc_map[tuple(sorted((N['kc'], N['rkf'])))] = align_pc['rkf']

    for kind in ('knuckle', 'arm', 'anchor'):
        sp, dp, de, st, cutoff = sec[kind]
        extra_opt = f',"dampCutoffHz":{cutoff}' if cutoff else ''
        w(f'        {{"beamSpring":{int(sp)},"beamDamp":{dp},"beamDeform":{json.dumps(de if isinstance(de, str) else int(de))},"beamStrength":"{st}"{extra_opt}}},')
        seen = set()
        for a, b, k_ in beams:
            if k_ != kind: continue
            key = tuple(sorted((a, b)))
            if key in seen: continue
            seen.add(key)
            if kind == 'arm' and key in pc_map:
                w(f'        ["{a}","{b}",{{"beamPrecompression":{pc_map[key]:.5f},"beamPrecompressionTime":0.5}}],')
            else:
                w(f'        ["{a}","{b}"],')
    w('        {"dampCutoffHz":""},')
    if F:
        # Steering damper (parallel to hydro, so it absorbs knuckle chatter instead of injecting damping noise into FFB).
        # ks-mlf and kc-mlr also carry steering lock-stop bounds (clear across -36..+46 deg & +-80 mm travel, hard-stop ~52 deg).
        w('        {"beamPrecompression":1,"beamType":"|BOUNDED","beamLongBound":1.0,"beamShortBound":1.0},')
        w('        {"beamSpring":0,"beamDamp":60,"beamDeform":16800,"beamStrength":42000},')
        w('        {"beamLimitSpring":0,"beamLimitDamp":0},')
        for s_ in ('l', 'r'):
            N = names[s_]
            for a, b in ((N['ks'], N['mlr']), (N['kc'], N['mlf'])):
                w(f'        ["{a}","{b}",{{"beamDampVelocitySplit":0.05,"beamDampFast":500,"dampCutoffHz":500}}],')
        w('        {"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX","beamLimitSpring":3001000,"beamLimitDamp":250,"boundZone":0.02},')
        for s_ in ('l', 'r'):
            N = names[s_]
            w(f'        ["{N["ks"]}","{N["mlf"]}",{{"beamShortBound":0.215,"beamDampVelocitySplit":0.05,"beamDampFast":500,"dampCutoffHz":500}}],')
            w(f'        ["{N["kc"]}","{N["mlr"]}",{{"beamShortBound":0.185,"beamDampVelocitySplit":0.05,"beamDampFast":500,"dampCutoffHz":500}}],')
        w('        {"boundZone":""},')
        w('        ' + base)
    k_sp = d['k_spring'] * (1.12 if sport else 1.0)
    c = d['c_spring'] * (1.15 if sport else 1.0)
    # 0330 Sports Package lowers ride height by 10 mm at the wheel -> reduces static spring preload by 0.010 * MR
    pre_sp = ((d['sprung'] * G / d['MR']) / k_sp - 0.010 * d['MR']) if sport else d['preload_range']
    w(f'        {{"beamSpring":{int(round(k_sp))},"beamDamp":0,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX","precompressionRange":{pre_sp:.4f},"beamPrecompressionTime":0}},')
    for s_ in ('l', 'r'):
        w(f'        ["{p}sb{s_}","{p}st{s_}"],')
    w('        {"precompressionRange":0,"beamPrecompressionTime":0},')
    w('        {"beamPrecompression":1,"beamType":"|BOUNDED","beamLongBound":1.0,"beamShortBound":1.0},')
    w(f'        {{"beamSpring":0,"beamDamp":{int(round(c))},"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"}},')
    w('        {"beamLimitSpring":0,"beamLimitDamp":0},')
    opts = (f'{{"beamDampFast":{int(round(c*DAMP_FAST))},"beamDampRebound":{int(round(c*DAMP_REBOUND))},'
            f'"beamDampReboundFast":{int(round(c*DAMP_REBOUND_FAST))},"beamDampVelocitySplit":{DAMP_VSPLIT},"dampCutoffHz":{DAMP_CUTOFF_HZ}}}')
    for s_ in ('l', 'r'):
        w(f'        ["{p}sb{s_}","{p}st{s_}",{opts}],')
    w('        {"beamPrecompression":1,"beamType":"|BOUNDED","beamLongBound":1.0,"beamShortBound":1.0},')
    w('        {"beamSpring":0,"beamDamp":0,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
    w('        {"beamLimitSpring":40000,"beamLimitDamp":2000},')
    soft_bump = '{"longBoundRange":0.08,"shortBoundRange":0.035,"boundZone":0.05,"beamLimitDampRebound":0,"dampCutoffHz":500}'
    for s_ in ('l', 'r'):
        w(f'        ["{p}sb{s_}","{p}st{s_}",{soft_bump}],')
    w('        {"beamSpring":0,"beamDamp":0,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
    w('        {"beamLimitSpring":600000,"beamLimitDamp":4000},')
    hard_bump = '{"longBoundRange":0.08,"shortBoundRange":0.05,"boundZone":0.025,"beamLimitDampRebound":0,"dampCutoffHz":500}'
    for s_ in ('l', 'r'):
        w(f'        ["{p}sb{s_}","{p}st{s_}",{hard_bump}],')
    w('        {"beamPrecompression":1,"beamType":"|BOUNDED","beamLongBound":1.0,"beamShortBound":1.0},')
    w('        {"beamSpring":0,"beamDamp":0,"beamDeform":100000,"beamStrength":"FLT_MAX"},')
    w('        {"beamLimitSpring":801000,"beamLimitDamp":2000},')
    kn_lim = '{"longBoundRange":0.085,"shortBoundRange":0.08,"boundZone":0.02,"beamLimitDampRebound":0,"dampCutoffHz":500}'
    for s_ in ('l', 'r'):
        w(f'        ["{p}kb{s_}","{p}st{s_}",{kn_lim}],')
    # Cross-car |SUPPORT stops prevent wishbones from flipping over-center into the body on heavy bump/curb hits.
    w('        {"beamPrecompression":0.88,"beamType":"|SUPPORT","beamLongBound":3.0,"beamShortBound":1.0},')
    w('        {"beamSpring":3001000,"beamDamp":250,"beamDeform":100000,"beamStrength":"FLT_MAX"},')
    for s_, opp in (('l', 'r'), ('r', 'l')):
        N, O = names[s_], names[opp]
        for a, b in ((N['kb'], O['mlf']), (N['kb'], O['mlr']), (N['ku'], O['muf']), (N['ku'], O['mur']), (N['n_in'], O['mlf']), (N['n_in'], O['muf'])):
            w(f'        ["{a}","{b}"],')
    if F:
        # Steering lock-stop |SUPPORT beams: clear across full normal lock (-36..+46 deg) and +-80 mm travel,
        # but hard-stop the knuckle around ~50-55 deg so curb/snowbank hits cannot flip it over-center (FRONT_INVERT).
        w('        {"beamType":"|SUPPORT","beamLongBound":3.0,"beamShortBound":1.0},')
        w('        {"beamSpring":3001000,"beamDamp":250,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
        for s_ in ('l', 'r'):
            N = names[s_]
            for a, b, pc in (
                (N['ks'], N['muf'], 0.750),
                (N['kc'], N['rk'],  0.825),
                (N['kc'], N['mur'], 0.795),
            ):
                w(f'        ["{a}","{b}",{{"beamPrecompression":{pc}}}],')
    w('        ' + base)
    w('    ],')
    if F:
        f_ = d['steer_factor'] * STEER_SIGN
        w('    "hydros":[')
        w('        ["id1:","id2:"],')
        w(f'        {{"beamPrecompression":{align_pc["rk"]:.5f},"beamType":"|NORMAL","beamLongBound":1,"beamShortBound":1}},')
        w('        {"beamSpring":7501000,"beamDamp":25,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
        w(f'        ["{names["l"]["ks"]}","{names["l"]["rk"]}",{{"factor":{-f_:.5f},"steeringWheelLock":{d["wheel_lock"]},"inRate":1.25,"outRate":1.25}}],')
        w(f'        ["{names["r"]["ks"]}","{names["r"]["rk"]}",{{"factor":{f_:.5f},"steeringWheelLock":{d["wheel_lock"]},"inRate":1.25,"outRate":1.25}}],')
        w('    ],')
        w('    "variables":[')
        w('        ["name","type","unit","category","default","min","max","title","description"],')
        w('        ["$ffbstrength","range","","Chassis",1,0.5,2.0,"Force Feedback Multiplier","Scales the steering force feedback for this setup",{"minDis":50,"maxDis":200}],')
        w('    ],')
        w(f'    "input":{{"FFBcoef":"$=$ffbstrength*{FFB_COEF}"}},')
    w('},')

def emit_wheeldata(w, d, axle, WN, names, v):
    F = d['F']
    label = f" ({v['label']})" if v['label'] else ''
    winter = v['tire'] == 'winter'
    sport_20 = v['tire'] == 'sport_20'
    psi_var = '$tirepressure_F' if F else '$tirepressure_R'
    # Cold baseline from BMW 6895913 (36 / 41 PSI = 2.5 / 2.8 bar); wide realistic 14–52 PSI (~1.0–3.6 bar) slider
    psi_default, psi_min, psi_max = (36, 14, 52) if F else (41, 14, 52)
    tw = v['width'] if F else v['r_width']
    hw = v['hub_w'] if F else v['r_hub_w']
    rad = v.get('radius_f' if F else 'radius_r', TIRE_R)
    rim_r = v.get('rim_r', RIM_R)
    w_off = v.get('offset_f' if F else 'offset_r', 0.0)
    tire_kg = v.get('tire_kg_f' if F else 'tire_kg_r', 7.3 if tw <= 0.16 else 7.7)
    hub_kg = v.get('hub_kg_f' if F else 'hub_kg_r', WHEEL_HUB_KG)
    part_title = f'BMW i3 {"Front" if F else "Rear"} Wheels & Brakes{label}'
    vis_def = f"bmwi3_wheels_{v['vis']}_{axle}"
    w(f'"{WN}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":{json.dumps(part_title)},"value":{800 if sport_20 else 0}}},')
    w(f'    "slotType":"bmwi3_wheeldata_{axle}",')
    w('    "slots":[')
    w('        ["type","default","description"],')
    w(f'        ["bmwi3_wheel_visual_{axle}","{vis_def}","{"Front" if F else "Rear"} Rim Visual Style"],')
    w('    ],')
    w('    "variables":[')
    w('        ["name","type","unit","category","default","min","max","title","description"],')
    w(f'        ["{psi_var}","range","PSI","Tires",{psi_default},{psi_min},{psi_max},"{"Front" if F else "Rear"} Tire Pressure","Relative to atmospheric pressure",{"{"}"stepDis":0.5{"}"}],')
    w('    ],')
    w('    "pressureWheels":[')
    w('        ["name","hubGroup","group","node1:","node2:","nodeS","nodeArm:","wheelDir"],')
    W = lambda s: w('        ' + s)
    W('{"hasTire":true,"disableMeshBreaking":false,"disableHubMeshBreaking":false},')
    n_rays = 28 if F else 20
    ray_scale = 20.0 / n_rays
    base_side_k = 460 if sport_20 else (390 if winter else 400)
    side_k_per_psi = round(base_side_k * ray_scale, 2)
    hub_tread_k = int(round(651000 * ray_scale))
    hub_side_k = int(round(701000 * ray_scale))
    hub_damp = round(12 * ray_scale)
    W(f'{{"radius":{rad:.4f},"tireWidth":{tw:.3f},"hubRadius":{rim_r:.4f},"hubWidth":{hw:.3f},"wheelOffset":{w_off:.4f},"numRays":{n_rays}}},')
    W(f'{{"hubTreadBeamSpring":{hub_tread_k},"hubTreadBeamDamp":{hub_damp},"hubPeripheryBeamSpring":{hub_tread_k},"hubPeripheryBeamDamp":{hub_damp}}},')
    W(f'{{"hubSideBeamSpring":{hub_side_k},"hubSideBeamDamp":{hub_damp},"hubBeamDeform":40000,"hubBeamStrength":78000}},')
    W(f'{{"hubWeight":{hub_kg},"tireWeight":{tire_kg},"hubNodeMaterial":"|NM_METAL","hubFrictionCoef":0.5}},')
    W('{"enableTireReinfBeams":false,"enableTireLbeams":true,"enableTireSideReinfBeams":false,"enableTreadReinfBeams":true,"enableTirePeripheryReinfBeams":true},')
    W(f'{{"wheelSideBeamSpring":"$={psi_var}*{side_k_per_psi}","wheelSideBeamDamp":{round(45*ray_scale)},"wheelSideBeamSpringExpansion":{int(round(301000*ray_scale))},"wheelSideBeamDampExpansion":{round(40*ray_scale)}}},')
    W('{"wheelSideTransitionZone":0.12,"wheelSideBeamPrecompression":0.97},')
    W(f'{{"wheelReinfBeamSpring":{int(round(25000*ray_scale))},"wheelReinfBeamDamp":{round(150*ray_scale)},"wheelReinfBeamDampCutoffHz":500,"wheelReinfBeamPrecompression":0.98}},')
    W(f'{{"wheelTreadBeamSpring":{int(round(48000*ray_scale))},"wheelTreadBeamDamp":{round(70*ray_scale)},"wheelTreadBeamDampCutoffHz":500,"wheelTreadBeamPrecompression":0.98}},')
    W(f'{{"wheelTreadReinfBeamSpring":{int(round(111000*ray_scale))},"wheelTreadReinfBeamDamp":{round(50*ray_scale)},"wheelTreadReinfBeamDampCutoffHz":500,"wheelTreadReinfBeamPrecompression":0.98}},')
    W(f'{{"wheelPeripheryBeamSpring":{int(round(40000*ray_scale))},"wheelPeripheryBeamDamp":{round(30*ray_scale)},"wheelPeripheryBeamDampCutoffHz":500,"wheelPeripheryBeamPrecompression":0.98}},')
    W(f'{{"wheelPeripheryReinfBeamSpring":{int(round(91000*ray_scale))},"wheelPeripheryReinfBeamDamp":{round(30*ray_scale)},"wheelPeripheryReinfBeamDampCutoffHz":500,"wheelPeripheryReinfBeamPrecompression":0.98}},')
    W(f'{{"nodeMaterial":"|NM_RUBBER","triangleCollision":false,"pressurePSI":"{psi_var}","dragCoef":3}},')
    if winter:
        W('{"frictionCoef":0.94,"slidingFrictionCoef":0.90,"stribeckVelMult":1.15,"treadCoef":0.92,"noLoadCoef":1.25,"loadSensitivitySlope":0.000170,"fullLoadCoef":0.46,"softnessCoef":0.78},')
    elif sport_20:
        W('{"frictionCoef":1.04,"slidingFrictionCoef":0.96,"stribeckVelMult":1.22,"treadCoef":0.68,"noLoadCoef":1.34,"loadSensitivitySlope":0.000155,"fullLoadCoef":0.50,"softnessCoef":0.62},')
    else:
        W('{"frictionCoef":1.00,"slidingFrictionCoef":0.95,"stribeckVelMult":1.2,"treadCoef":0.72,"noLoadCoef":1.31,"loadSensitivitySlope":0.000165,"fullLoadCoef":0.48,"softnessCoef":0.68},')
    W('{"wheelSideBeamDeform":22000,"wheelSideBeamStrength":28000,"wheelTreadBeamDeform":14000,"wheelTreadBeamStrength":18000,"wheelPeripheryBeamDeform":55000,"wheelPeripheryBeamStrength":55000},')
    bt = 2350 if F else 950
    bt_type = '"vented-disc"' if F else '"disc"'
    bt_vent = 1.0 if F else 0.45
    bt_mass = 5.4 if F else 3.6
    abs_slip = 0.18 if F else 0.16
    bspr = 75 if F else 65
    W(f'{{"brakeTorque":{bt},"brakeInputSplit":1,"brakeSplitCoef":1,"parkingTorque":{0 if F else 1200},"brakeSpring":{bspr}}},')
    W(f'{{"enableBrakeThermals":true,"brakeDiameter":0.28,"brakeMass":{bt_mass},"brakeType":{bt_type},"rotorMaterial":"steel","brakeVentingCoef":{bt_vent},"squealCoefNatural":0,"squealCoefLowSpeed":0}},')
    W(f'{{"absSlipRatioTarget":{abs_slip}}},')
    W('{"selfCollision":false,"collision":true},')
    for s_, tag, wd in (('r', 'R', 1), ('l', 'L', -1)):
        N = names[s_]; nm_ = ('F' if F else 'R') + tag
        if F:
            extra = f',{{"steerAxisUp:":"{N["ku"]}","steerAxisDown:":"{N["kb"]}"}}'
        else:
            extra = f',{{"torqueCoupling:":"rtra","torqueArm:":"rdiff","torqueArm2:":"rx1{s_}"}}'
        W('{"axleBeams":[]},')
        W(f'["{nm_}","wheel_{nm_}","tire_{nm_}","{N["n_out"]}","{N["n_in"]}",9999,"{N["kc"]}",{wd}{extra}],')
    W('{"selfCollision":true},')
    W('{"brakeTorque":0},{"parkingTorque":0},{"enableBrakeThermals":false},')
    w('    ],')
    if not F:
        w('    "powertrain":[["type","name","inputName","inputIndex"],')
        for t_ in ('L', 'R'):
            w(f'        ["shaft","spindleR{t_}","wheelaxleR{t_}",1,{{"connectedWheel":"R{t_}","uiName":"Rear {"Left" if t_=="L" else "Right"} Axle","friction":0.80,"dynamicFriction":0.0020,"electricsName":"wheelaxleR{t_}"}}],')
        w('    ],')
    w('},')

def emit_swaybar(w, d, axle, names, sport=False):
    F = d['F']; p = 'f' if F else 'r'
    y0 = d['y0']
    axis_l, axis_r = ('fx2l', 'fx2r') if F else ('rs1l', 'rs1r')
    bar_end_l, bar_end_r = (0.45, y0, 0.25), (-0.45, y0, 0.25)
    sb_l, sb_r = names['l']['sb'], names['r']['sb']
    lever = math.hypot(bar_end_l[1] - BODY_NODES[axis_l][1], bar_end_l[2] - BODY_NODES[axis_l][2])
    base_k = (SWAYBAR_SPRING_F_SPORT if sport else SWAYBAR_SPRING_F) if F else SWAYBAR_SPRING_R
    spring = round(base_k * (lever / SWAYBAR_LEVER) ** 2)
    part_name = f"bmwi3_swaybar_{axle}_sport" if sport else f"bmwi3_swaybar_{axle}"
    label_ext = " Sport (0330)" if sport else ""
    w(f'"{part_name}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"BMW i3 {"Front" if F else "Rear"} Sway Bar{label_ext}","value":{450 if sport else 300}}},')
    w(f'    "slotType":"bmwi3_swaybar_{axle}",')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"selfCollision":false},{"collision":false},{"nodeMaterial":"|NM_METAL"},{"frictionCoef":0.5},')
    w(f'        {{"group":"bmwi3_swaybar_{axle}"}},{{"nodeWeight":{SWAYBAR_NODE_KG}}},')
    w(f'        ["arb{p}l",{fmt(bar_end_l[0])},{fmt(bar_end_l[1])},{fmt(bar_end_l[2])}],')
    w(f'        ["arb{p}r",{fmt(bar_end_r[0])},{fmt(bar_end_r[1])},{fmt(bar_end_r[2])}],')
    w('        {"group":""},')
    w('    ],')
    w('    "torsionbars":[')
    w('        ["id1:","id2:","id3:","id4:"],')
    w(f'        {{"spring":{spring},"damp":10,"deform":10000,"strength":9999999}},')
    w(f'        ["arb{p}r","{axis_r}","{axis_l}","arb{p}l",{{"vkTag":"arb_{axle}"}}],')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('        {"beamSpring":2501000,"beamDamp":100,"beamDeform":15000,"beamStrength":312000},')
    w(f'        ["arb{p}l","{sb_l}",{{"name":"arb_link_{axle}L","vkTag":"arb_link_{axle}L"}}],')
    w(f'        ["arb{p}r","{sb_r}",{{"name":"arb_link_{axle}R","vkTag":"arb_link_{axle}R"}}],')
    w(f'        ["arb{p}l","{axis_l}"],')
    w(f'        ["arb{p}r","{axis_r}"],')
    w(f'        ["arb{p}l","{axis_r}"],')
    w(f'        ["arb{p}r","{axis_l}"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('    ],')
    w('},')

if __name__ == '__main__':
    budget = dict(wheel_kg_each=WHEEL_HUB_KG + WHEEL_TIRE_KG, axles={})
    rep = []
    tot_m = 4 * (WHEEL_HUB_KG + WHEEL_TIRE_KG)
    tot_mom = 2 * (WHEEL_HUB_KG + WHEEL_TIRE_KG) * (Y_F + Y_R)
    tot_z = 4 * (WHEEL_HUB_KG + WHEEL_TIRE_KG) * HUB_Z
    for ax in 'FR':
        d = build_axle(ax)
        r = write_axle(d, ax)
        sb_mass = 2 * SWAYBAR_NODE_KG
        tot_m += r['mass'] + sb_mass
        tot_mom += r['moment'] + sb_mass * (Y_F if ax == 'F' else Y_R)
        tot_z += r['zmoment'] + sb_mass * 0.25
        budget['axles'][ax] = r
        rep.append((ax, d, r))
    budget.update(
        suspension_and_wheel_mass_kg=tot_m, y_moment=tot_mom, z_moment=tot_z,
        cg_target_z=CG_Z_TARGET, target_kg=M_TARGET, front_frac=FRONT_FRAC,
        cg_target_y=Y_F + (1 - FRONT_FRAC) * WB,
    )
    json.dump(budget, open(f"{OUT}/mass_budget.json", 'w'), indent=1)
    for ax, d, r in rep:
        print(f"== axle {ax}: nodes {r['nodes']}, beams {r['beams']}, mass {r['mass']:.1f} kg (+{2*(WHEEL_HUB_KG+WHEEL_TIRE_KG):.1f} kg wheels)")
        print(f"   MR {d['MR']:.3f}  spring {d['k_spring']:.0f} N/m  damper {d['c_spring']:.0f} Ns/m  preload {d['preload_range']*1000:.1f} mm  bump_obj {d['bump_obj']:.4f}")
        for s in d['sweep']:
            print(f"     dz {s['dz']*1000:+4.0f} mm: toe {s['toe']:+.3f} deg  camber {s['camber']:+.3f} deg  dL {s['dL']*1000:+.1f} mm")
        if ax == 'F':
            print(f"   steering: factor {d['steer_factor']:.4f}  outer {d['steer_outer']:.1f} deg  inner {d['steer_inner']:.1f} deg  Ackermann {d['ack_pct']:.0f}%  lock {d['wheel_lock']} ({d['wheel_lock']*2/360:.2f} turns, {d['steer_ratio_center']:.2f}:1)  turnD {d['turn_d_outer']:.2f}..{d['turn_d_avg']:.2f} m")
    print(f"suspension+wheels total {tot_m:.1f} kg; CG-target y {budget['cg_target_y']:.4f} m")
