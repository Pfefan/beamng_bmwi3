#!/usr/bin/env python3
"""Generates bmwi3_suspension_F.jbeam / bmwi3_suspension_R.jbeam + mass_budget.json.
Each file holds two parts: the suspension (nodes/beams/hydros) and its wheeldata (pressureWheels incl. brakes).
GEOMETRY IS AN ENGINEERING APPROXIMATION (double-wishbone-style, tie-rod/toe-link). It is NOT claimed to be the real
BMW i3 layout (real i3 layout: UNKNOWN / not verified). All numbers ESTIMATE. Not tested in BeamNG.
Run order: gen_suspension.py <outdir>  ...  gen_chassis.py <outdir>/bmwi3_chassis.jbeam (see build.sh)
"""
import sys, json, math
import numpy as np
from scipy.optimize import least_squares, brentq
from scipy.spatial.transform import Rotation as Rot
from bmwi3_params import *
from bmwi3_structure import NODES as BODY_NODES, anchors

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
CG_Z_TARGET = 0.55   # vehicle-coordinate z of the CG = 0.49 m above ground (ESTIMATE; real i3 CG height UNKNOWN)
STEER_SIGN = -1     # flip to -1 if in-game steering is reversed (UNKNOWN until tested)
FFB_COEF = 4.0      # steering force feedback base coefficient (Session 15, see emit_suspension); in-game: Tuning > Chassis > FFB multiplier
G = 9.81
V = lambda *a: np.array(a, float)

# ---------------- per-axle design (left side, x>0). dy are offsets from the axle line y0.
def design(axle, ks_dy=0.140):
    F = axle == 'F'
    y0 = Y_F if F else Y_R
    hx = (TRACK_F if F else TRACK_R) / 2
    d = dict(F=F, y0=y0, hx=hx)
    hw = 0.08                                   # half distance between axle nodes
    d['ax_in']  = V(hx-hw, y0, HUB_Z)
    d['ax_out'] = V(hx+hw, y0, HUB_Z)
    d['ax_c']   = V(hx, y0, HUB_Z)
    # Session 15: front caster 4.3 -> 6.4 deg and mechanical trail 11 -> 27 mm (dossier alignment: caster +5.5..+7 deg).
    # 11 mm trail gave almost no self-aligning torque: light FFB and wheels that stayed at full lock.
    d['kb'] = V(hx-0.050, y0-(0.010 if F else 0.0), HUB_Z-0.200)  # lower ball joint  (kingpin inclination ~8.5 deg)
    d['ku'] = V(hx-0.110, y0+(0.035 if F else 0.0), HUB_Z+0.200)  # upper ball joint  (caster ~6.4 deg front)
    d['ks'] = V(hx-0.065, y0+ks_dy, HUB_Z-0.060)      # steering arm / toe-link outer joint
    d['kc'] = V(hx-0.040, y0-0.165, HUB_Z)            # brake caliper / nodeArm (session 10 fix F.5: 0.130->0.165 m forward of axle to clear 0.15 m validator threshold; rotor radius 0.13 m so slightly past rotor edge, acceptable for draft)
    d['mlf']= V(0.42, y0-0.30, GROUND_Z+0.16)
    d['mlr']= V(0.42, y0+0.28, GROUND_Z+0.16)
    d['muf']= V(0.40, y0-0.20, HUB_Z+0.18)
    d['mur']= V(0.40, y0+0.20, HUB_Z+0.18)
    d['sb'] = V(hx-0.165, y0, GROUND_Z+0.300)         # shock bottom: spring perch raised 0.14 m ABOVE the arm plane (session 7: in-plane node was a soft vertical mechanism)
    d['st'] = V(0.50, y0, GROUND_Z+0.92)              # shock top (tower)
    d['rk'] = V(0.20, y0+0.140, HUB_Z-0.080)          # rack end / toe-link inner joint (optimised below)
    return d

# ---------------- kinematics (own solver; ESTIMATE; not BeamNG)
KN = ['ax_in','ax_out','kb','ku','ks','kc']
def solve_knuckle(d, dz, rk=None):
    rk = d['rk'] if rk is None else rk
    P0 = {k: d[k] for k in KN}
    pivot = d['ax_c']
    def pose(x):
        R = Rot.from_rotvec(x[:3]); t = x[3:]
        return {k: R.apply(P0[k]-pivot)+pivot+t for k in KN}
    def res(x):
        P = pose(x)
        r = [np.linalg.norm(P['kb']-d['mlf'])-np.linalg.norm(d['kb']-d['mlf']),
             np.linalg.norm(P['kb']-d['mlr'])-np.linalg.norm(d['kb']-d['mlr']),
             np.linalg.norm(P['ku']-d['muf'])-np.linalg.norm(d['ku']-d['muf']),
             np.linalg.norm(P['ku']-d['mur'])-np.linalg.norm(d['ku']-d['mur']),
             np.linalg.norm(P['ks']-rk)-np.linalg.norm(d['ks']-rk),
             (pivot+x[3:])[2]-(pivot[2]+dz)]
        return r
    s = least_squares(res, np.zeros(6), xtol=1e-14, ftol=1e-14)
    return pose(s.x), s

def lower_arm_angle(d, kb_new):
    a = d['mlr']-d['mlf']; a = a/np.linalg.norm(a)
    def perp(p): v = p-d['mlf']; return v-np.dot(v,a)*a
    v0, v1 = perp(d['kb']), perp(kb_new)
    ang = math.atan2(np.dot(np.cross(v0,v1),a), np.dot(v0,v1))
    return ang, a

def sweep(d, dzs=(-0.08,-0.04,0.0,0.04,0.08)):
    out=[]
    L0 = np.linalg.norm(d['sb']-d['st'])
    for dz in dzs:
        P, s = solve_knuckle(d, dz)
        axis = P['ax_out']-P['ax_in']
        toe = math.degrees(math.atan2(axis[1], axis[0]))
        camber = -math.degrees(math.atan2(axis[2], axis[0]))   # positive = top outward (left wheel)
        ang, a = lower_arm_angle(d, P['kb'])
        sb = Rot.from_rotvec(a*ang).apply(d['sb']-d['mlf'])+d['mlf']
        out.append(dict(dz=dz, toe=toe, camber=camber, dL=np.linalg.norm(sb-d['st'])-L0,
                        ok=bool(s.cost<1e-12), dx=P['ax_c' ] if False else None))
    return out

def optimise_rk(d):
    """Pick the rack-end / toe-link inner point (x,y,z) that minimises toe change over +-80 mm wheel travel (own solver, ESTIMATE)."""
    from scipy.optimize import minimize
    y0=d['y0']
    def f(p):
        dd = dict(d); dd['rk'] = V(*p)
        t=[]
        for dz in (-0.08,-0.04,0.04,0.08):
            P,s = solve_knuckle(dd, dz)
            ax = P['ax_out']-P['ax_in']; t.append(math.degrees(math.atan2(ax[1],ax[0])))
        return float(np.sum(np.square(t)))
    # bounded box: an unbounded optimum is an infinitely long rod (no bump steer, no steering)
    ky=d['ks'][1]
    bnds=[(0.10,0.35),(ky-0.08,ky+0.08),(HUB_Z-0.22,HUB_Z+0.05)]   # rod stays roughly lateral (rack behind axle for the front, toe link for the rear)
    best=None
    for x0 in (0.15,0.25,0.33):
        r = minimize(f, [x0, ky, HUB_Z-0.08], method='Nelder-Mead', bounds=bnds, options=dict(xatol=1e-4,fatol=1e-6,maxiter=600))
        if best is None or r.fun<best.fun: best=r
    d['rk'] = V(*best.x)
    return best.fun

def steer_geometry(d, dL_over_L):
    """rotate knuckle about kingpin axis until |ks-rk| changes by dL/L. returns wheel steer angle [deg], +left."""
    axis = d['ku']-d['kb']; axis/=np.linalg.norm(axis)
    L0 = np.linalg.norm(d['ks']-d['rk'])
    def rod(delta):
        R = Rot.from_rotvec(axis*math.radians(delta))
        ks = R.apply(d['ks']-d['kb'])+d['kb']
        return np.linalg.norm(ks-d['rk'])/L0-1
    delta = brentq(lambda x: rod(x)-dL_over_L, -60, 60)
    R = Rot.from_rotvec(axis*math.radians(delta))
    a = R.apply(d['ax_out']-d['ax_in'])
    return math.degrees(math.atan2(a[1], a[0])), delta

# ---------------- mass accounting (kg, ESTIMATE)
# Session 15b: raised wheel+tire mass to 16.8 kg (closer to real 19" i3 forged rim + 155/70R19 tire ~16 kg) so hub/tire
# beams can run at vanilla stiffness without hitting explicit-integrator limits.
WHEEL_HUB_KG, WHEEL_TIRE_KG = 11.2, 5.6    # rim+hub (0.35 kg/node) / tire (0.175 kg/node)
NW = dict(ax=4.0, kb=5.0, ku=4.0, ks=3.0, kc=4.0, mount=3.0, tower=8.0, sb=5.0)   # session 4: heavier nodes for explicit-integrator stability
# Session 15b: stiffened knuckle/arm/anchor springs (was 2.5/2.0/2.0 MN/m) to eliminate rear-wheel wobble under full EV torque.
KS_KN, KS_ARM, KS_ANCH = 5.0e6, 5.0e6, 3.5e6
ANCHOR_DEFORM = 45000    # [N] per mount-to-body beam; five or more beams share each mount
# split-damper variant: bump-slow = lumped damper value; other ratios adapted from eSBR (SAMPLE_REFERENCE 3900/2300/7300/3390, split 0.08 m/s)
DAMP_FAST, DAMP_REBOUND, DAMP_REBOUND_FAST, DAMP_VSPLIT, DAMP_CUTOFF_HZ = 0.59, 1.87, 0.87, 0.08, 500
def mirror(p): return V(-p[0], p[1], p[2])

def build_axle(axle):
    F = axle == 'F'
    TARGET_OUTER = 31.0      # ESTIMATE: from ~9.9 m kerb-to-kerb (UNKNOWN exact), outer road-wheel angle
    if F:
        cands = []
        for dy in (0.10,0.12,0.14,0.16,0.18,0.20,0.22):
            dd = design(axle, dy); bump = optimise_rk(dd)
            try:
                f = brentq(lambda x: -steer_geometry(dd, x)[0]-TARGET_OUTER, 0.001, 0.25)
                outer = -steer_geometry(dd, f)[0]; inner = steer_geometry(dd, -f)[0]
            except ValueError:
                continue
            ack = 100*(1/math.tan(math.radians(outer))-1/math.tan(math.radians(inner)))/(TRACK_F/WB)
            cands.append((abs(ack-70)+3*bump, dy, ack, bump, f))
        if not cands: raise SystemExit('no feasible steering arm length found')
        cands.sort(); d = design(axle, cands[0][1]); bump = optimise_rk(d)
        d['ks_dy_choice']=cands[0][1]; d['ks_candidates']=cands
    else:
        d = design(axle); bump = optimise_rk(d)
    k = sweep(d)
    # --- spring/damper (ESTIMATE): ride frequency target, motion ratio from the kinematic sweep
    dz = np.array([r['dz'] for r in k]); dL = np.array([r['dL'] for r in k])
    MR = float(np.polyfit(dz, dL, 1)[0])                    # dL_spring / dz_wheel (compression sign handled below)
    MRa = abs(MR)
    corner = M_TARGET*(FRONT_FRAC if F else 1-FRONT_FRAC)/2
    unsprung = WHEEL_HUB_KG+WHEEL_TIRE_KG + 2*NW['ax']+NW['kb']+NW['ku']+NW['ks']+NW['kc']+NW['sb']+0.5*4*NW['mount']
    sprung = corner-unsprung
    fr = 1.30 if F else 1.50; zeta = 0.30   # Session 15: dossier ride frequencies (1.3/1.5 Hz, basis of its 21/39 N/mm estimate)
    kw = sprung*(2*math.pi*fr)**2; cw = 2*zeta*math.sqrt(kw*sprung)
    ks_s = kw/MRa**2; cs_s = cw/MRa**2
    Fw = sprung*G; Fs = Fw/MRa; pre = Fs/ks_s               # precompressionRange [m] (DOCS: positive lengthens at spawn)
    d.update(MR=MRa, kw=kw, cw=cw, k_spring=ks_s, c_spring=cs_s, preload_range=pre, sprung=sprung, unsprung=unsprung,
             bump_obj=bump, sweep=k)
    # --- steering
    if F:
        # left-side geometry: rod shortens (-f) when the left wheel turns left (inner wheel); rod lengthens (+f) on the mirrored right wheel (outer wheel)
        f = brentq(lambda x: -steer_geometry(d, x)[0]-TARGET_OUTER, 0.001, 0.25)
        outer = -steer_geometry(d, f)[0]; inner = steer_geometry(d, -f)[0]
        ack_ideal = math.degrees(math.atan(WB/(WB/math.tan(math.radians(outer))-TRACK_F)))
        d.update(steer_factor=f, steer_outer=outer, steer_inner=inner, ack_ideal_inner=ack_ideal,
                 ack_pct=100*(1/math.tan(math.radians(outer))-1/math.tan(math.radians(inner)))/(TRACK_F/WB),
                 wheel_lock=round((outer+inner)/2*14/10)*10)   # 14:1 ratio is the project's ESTIMATE target
    return d

def fmt(v): return f"{v:.4f}"

def write_axle(d, axle):
    F = d['F']; p = 'f' if F else 'r'; PN = f"bmwi3_suspension_{axle}"; WN = f"bmwi3_wheeldata_{axle}"
    nodes = []   # (name,pos,weight)
    beams = []   # (a,b,kind)
    mass = 0.0; moment = 0.0; zmoment = 0.0
    names = {}
    for s_, sg in (('l',1),('r',-1)):
        def nm(base): return f"{p}{base}{s_}"
        pos = {}
        for base in ('kb','ku','ks','kc','mlf','mlr','muf','mur','sb','st','rk'):
            q = d[base]; pos[base] = q if sg==1 else mirror(q)
        ain = d['ax_in'] if sg==1 else mirror(d['ax_in']); aout = d['ax_out'] if sg==1 else mirror(d['ax_out'])
        # axle node naming (DOCS naming scheme): left inner fw1l / outer fw1ll ; right inner fw1r / outer fw1rr
        n_in = f"{p}w1{s_}"; n_out = f"{p}w1{s_}{s_}"
        names[s_] = dict(n_in=n_in, n_out=n_out, kb=nm('kb'), ku=nm('ku'), ks=nm('ks'), kc=nm('kc'), rk=nm('rk'),
                sb=nm('sb'), st=nm('st'), mlf=nm('mlf'), mlr=nm('mlr'), muf=nm('muf'), mur=nm('mur'))
        nodes += [(n_in, ain, NW['ax'], 'hub'), (n_out, aout, NW['ax'], 'hub'),
                  (nm('kb'), pos['kb'], NW['kb'], 'hub'), (nm('ku'), pos['ku'], NW['ku'], 'hub'),
                  (nm('ks'), pos['ks'], NW['ks'], 'hub'), (nm('kc'), pos['kc'], NW['kc'], 'hub'),
                  (nm('sb'), pos['sb'], NW['sb'], 'arm'),
                  (nm('mlf'), pos['mlf'], NW['mount'], 'mount'), (nm('mlr'), pos['mlr'], NW['mount'], 'mount'),
                  (nm('muf'), pos['muf'], NW['mount'], 'mount'), (nm('mur'), pos['mur'], NW['mount'], 'mount'),
                  (nm('st'), pos['st'], NW['tower'], 'mount'), (nm('rk'), pos['rk'], NW['mount'], 'mount')]
    P = {n: q for n, q, w, g in nodes}
    for n, q, w, g in nodes: mass += w; moment += w*q[1]; zmoment += w*q[2]
    # --- beams
    for s_ in ('l','r'):
        N = names[s_]; nm = lambda b: f"{p}{b}{s_}"
        kn = [N['n_in'], N['n_out'], N['kb'], N['ku'], N['ks'], N['kc']]
        for i in range(len(kn)):
            for j in range(i+1, len(kn)): beams.append((kn[i], kn[j], 'knuckle'))
        beams += [(N['kb'], nm('mlf'), 'arm'), (N['kb'], nm('mlr'), 'arm'),
                  (nm('sb'), nm('mlf'), 'arm'), (nm('sb'), nm('mlr'), 'arm'), (nm('sb'), N['kb'], 'arm'),
                  (N['ku'], nm('muf'), 'arm'), (N['ku'], nm('mur'), 'arm'),
                  (nm('sb'), nm('st'), 'spring')]
        if not F: beams.append((N['ks'], nm('rk'), 'arm'))     # rear: fixed-length toe link
        # anchors of the mount nodes to the body structure
        for b in ('mlf','mlr','muf','mur','st','rk'):
            for k_ in anchors(P[nm(b)]): beams.append((nm(b), k_, 'anchor'))
    # --- emit JSON-ish text
    L = []; w = L.append
    w('{')
    for suffix, damper in SUSPENSION_VARIANTS:
        emit_suspension(w, d, axle, PN + suffix, WN, nodes, beams, names, damper)
    for suffix, v in WHEELDATA_VARIANTS:
        if F and not v['front']: continue
        emit_wheeldata(w, d, axle, WN + suffix, names, v)
    # Session 12 (Phase A #4): swaybar part (front + rear), per eSBR pattern in sbr_suspension_F/R.jbeam
    emit_swaybar(w, d, axle, names)
    w('}')
    open(f"{OUT}/bmwi3_suspension_{axle}.jbeam", 'w').write("\n".join(L)+"\n")
    return dict(mass=mass, moment=moment, zmoment=zmoment, nodes=len(nodes), beams=len({tuple(sorted((a,b))) for a,b,k_ in beams}))

# Session 15b: split BOUNDED damper (1.87x rebound) is now the default to suppress rear wheel hop under full EV torque.
SUSPENSION_VARIANTS = [('', 'split'), ('_lumped', 'lumped')]
WHEELDATA_VARIANTS = [
    ('',          dict(front=True,  brakes=True,  torque=True,  shafts=True,  tire='base',   label='')),
    ('_nobrakes', dict(front=True,  brakes=False, torque=True,  shafts=True,  tire='base',   label='BISECT: no service/parking brake')),
    ('_notorque', dict(front=False, brakes=True,  torque=False, shafts=True,  tire='base',   label='BISECT: no drivetrain torque reaction')),
    ('_nopt',     dict(front=False, brakes=True,  torque=False, shafts=False, tire='base',   label='BISECT: no torque reaction, no wheel shafts (for inert motor)')),
    ('_tire12',   dict(front=True,  brakes=True,  torque=True,  shafts=True,  tire='robust', label='BISECT: robust tire (12 rays, no tread/periphery reinf)')),
    ('_all',      dict(front=True,  brakes=False, torque=False, shafts=False, tire='robust', label='BISECT: all wheel variants combined')),
]

def emit_suspension(w, d, axle, PN, WN, nodes, beams, names, damper):
    F = d['F']; p = 'f' if F else 'r'
    label = '' if damper == 'lumped' else ', BISECT: split BOUNDED damper'
    w(f'"{PN}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"BMW i3 {"front" if F else "rear"} suspension (double-wishbone-style approximation, DRAFT{label})","value":1000}},')
    w(f'    "slotType":"bmwi3_suspension_{axle}",')
    w('    // DRAFT: geometry is an engineering approximation (NOT the verified BMW i3 layout). All values ESTIMATE. Not tested in BeamNG.')
    w('    "slots":[')
    w('        ["type","default","description"],')
    w(f'        ["{WN}","{WN}","{"Front" if F else "Rear"} Wheels (hubs, tires, brakes)",{{"coreSlot":true}}],')
    w(f'        ["bmwi3_swaybar_{axle}","bmwi3_swaybar_{axle}","{"Front" if F else "Rear"} Sway Bar"],')
    w('    ],')
    w('    "nodes":[')
    w('        ["id","posX","posY","posZ"],')
    w('        {"selfCollision":false},{"collision":false},{"nodeMaterial":"|NM_METAL"},{"frictionCoef":0.5},')
    cur = None
    for n, q, wt, g in nodes:
        grp = f"bmwi3_{g}_{axle}"
        if grp != cur: w(f'        {{"group":"{grp}"}},'); cur = grp
        w(f'        {{"nodeWeight":{wt}}},') if False else None
        w(f'        ["{n}",{fmt(q[0])},{fmt(q[1])},{fmt(q[2])},{{"nodeWeight":{wt}}}],')
    w('        {"group":""},')
    w('    ],')
    w('    "beams":[')
    w('        ["id1:","id2:"],')
    base = '{"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},'
    w('        '+base)
    # anchors yield before the arms do: a hard hit shifts the mounts in the body instead of springing back
    sec = {'knuckle': (KS_KN, 100, 'FLT_MAX', 'FLT_MAX', None),
           'arm':     (KS_ARM, 250, 80000, 'FLT_MAX', 500),
           'anchor':  (KS_ANCH, 100, ANCHOR_DEFORM, 'FLT_MAX', None)}
    for kind in ('knuckle','arm','anchor'):
        sp, dp, de, st, cutoff = sec[kind]
        extra_opt = f',"dampCutoffHz":{cutoff}' if cutoff else ''
        w(f'        {{"beamSpring":{int(sp)},"beamDamp":{dp},"beamDeform":{json.dumps(de if isinstance(de,str) else int(de))},"beamStrength":"{st}"{extra_opt}}},')
        seen = set()
        for a, b, k_ in beams:
            if k_ != kind: continue
            key = tuple(sorted((a,b)))
            if key in seen: continue
            seen.add(key); w(f'        ["{a}","{b}"],')
    w('        {"dampCutoffHz":""},')
    # springs: one precompression per beam is identical here
    c = d['c_spring']
    lumped = damper == 'lumped'
    w(f'        {{"beamSpring":{int(round(d["k_spring"]))},"beamDamp":{int(round(c)) if lumped else 0},"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX","precompressionRange":{d["preload_range"]:.4f},"beamPrecompressionTime":0}},')
    if lumped:
        w('        // coilover (spring+damper lumped in one NORMAL beam; no bump/rebound stops yet: UNKNOWN/TODO)')
    else:
        w('        // coil spring only (damping moved to the BOUNDED damper beam below; no bump/rebound stops yet)')
    for s_ in ('l','r'):
        w(f'        ["{p}sb{s_}","{p}st{s_}"],')
    w('        {"precompressionRange":0,"beamPrecompressionTime":0},')
    if not lumped:
        # DOCS (bounded beams page): separate damper beam, spring 0, limit spring/damp 0; duplicates on the same node pair are allowed for BOUNDED
        w('        {"beamPrecompression":1,"beamType":"|BOUNDED","beamLongBound":1.0,"beamShortBound":1.0},')
        w(f'        {{"beamSpring":0,"beamDamp":{int(round(c))},"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"}},')
        w('        {"beamLimitSpring":0,"beamLimitDamp":0},')
        w('        // damper: bump slow = old lumped value; fast/rebound ratios adapted from eSBR (SAMPLE_REFERENCE), ESTIMATE')
        opts = (f'{{"beamDampFast":{int(round(c*DAMP_FAST))},"beamDampRebound":{int(round(c*DAMP_REBOUND))},'
                f'"beamDampReboundFast":{int(round(c*DAMP_REBOUND_FAST))},"beamDampVelocitySplit":{DAMP_VSPLIT},"dampCutoffHz":{DAMP_CUTOFF_HZ}}}')
        for s_ in ('l','r'):
            w(f'        ["{p}sb{s_}","{p}st{s_}",{opts}],')
    # Session 12 (Phase A #3): Bump stops. 4-layer BOUNDED pattern per eSBR (sbr_suspension_F.jbeam lines 403-412).
    # Soft bump stop engages first (progressive), hard bump stop is the metal-on-metal failsafe.
    # Both BOUNDED on the same sb-st node pair as the spring/damper (BeamNG allows duplicates for BOUNDED).
    # Tuned for ~80 mm bump travel (drop_test showed 150 mm drop bottoms out without stops).
    w('        // soft bump stop (progressive engagement)')
    w('        {"beamPrecompression":1,"beamType":"|BOUNDED","beamLongBound":1.0,"beamShortBound":1.0},')
    w('        {"beamSpring":0,"beamDamp":0,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
    w('        {"beamLimitSpring":40000,"beamLimitDamp":2000},')
    soft_bump = '{"longBoundRange":0.08,"shortBoundRange":0.035,"boundZone":0.05,"beamLimitDampRebound":0,"dampCutoffHz":500}'
    for s_ in ('l','r'):
        w(f'        ["{p}sb{s_}","{p}st{s_}",{soft_bump}],')
    w('        // hard bump stop (metal-on-metal failsafe)')
    w('        {"beamSpring":0,"beamDamp":0,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
    w('        {"beamLimitSpring":200000,"beamLimitDamp":10000},')
    hard_bump = '{"longBoundRange":0.08,"shortBoundRange":0.05,"boundZone":0.025,"beamLimitDampRebound":0,"dampCutoffHz":500}'
    for s_ in ('l','r'):
        w(f'        ["{p}sb{s_}","{p}st{s_}",{hard_bump}],')
    w('        '+base)
    w('    ],')
    if F:
        f_ = d['steer_factor']*STEER_SIGN
        w('    "hydros":[')
        w('        ["id1:","id2:"],')
        w('        {"beamPrecompression":1.0,"beamType":"|NORMAL","beamLongBound":1,"beamShortBound":1},')
        w('        {"beamSpring":2001000,"beamDamp":25,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
        w('        // SIGN CONVENTION UNKNOWN until in-game test: assumes +steering input = left turn and DOCS "positive factor = extends at +input"')
        w(f'        ["{names["l"]["ks"]}","{names["l"]["rk"]}",{{"factor":{-f_:.5f},"steeringWheelLock":{d["wheel_lock"]},"inRate":1.25,"outRate":1.25}}],')
        w(f'        ["{names["r"]["ks"]}","{names["r"]["rk"]}",{{"factor":{f_:.5f},"steeringWheelLock":{d["wheel_lock"]},"inRate":1.25,"outRate":1.25}}],')
        w('    ],')
        # Session 15: force feedback. hydros.lua defaults FFBcoef to 1 (x1.2) when a vehicle sets none -- the cause of the
        # "almost no resistance" report. FFB force ~ FFBcoef * hydro displacement error ~ FFBcoef * F_rod / (k * L * factor).
        # eSBR: coef 20, k 12.0 MN/m, L 0.38 m, factor 0.255. Here k 2.0 MN/m, L ~0.38 m, factor ~0.24 -> coef ~3.1 for the
        # same feel per Newton of tie-rod force; FFB_COEF puts the default slightly above that (i3 EPS is not featherweight).
        w('    "variables":[')
        w('        ["name","type","unit","category","default","min","max","title","description"],')
        w('        ["$ffbstrength","range","","Chassis",1,0.5,2.0,"Force Feedback Multiplier","Scales the steering force feedback for this setup",{"minDis":50,"maxDis":200}],')
        w('    ],')
        w(f'    "input":{{"FFBcoef":"$=$ffbstrength*{FFB_COEF}"}},')
    w('},')

def emit_wheeldata(w, d, axle, WN, names, v):
    F = d['F']
    label = f", {v['label']}" if v['label'] else ''
    robust = v['tire'] == 'robust'
    w(f'"{WN}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"BMW i3 {"front" if F else "rear"} hubs/tires/brakes (DRAFT{label})","value":0}},')
    w(f'    "slotType":"bmwi3_wheeldata_{axle}",')
    w('    // Single-block wheel definition (hub + tire + brakes). Key names: DOCS pressure wheels page. Tire/hub beam values are the DOCS')
    w('    // advanced example values, NOT tuned for 155/70R19 (ESTIMATE). Brake sizes/torques ESTIMATE. Not tested in BeamNG.')
    w('    "pressureWheels":[')
    w('        ["name","hubGroup","group","node1:","node2:","nodeS","nodeArm:","wheelDir"],')
    W = lambda s: w('        '+s)
    # Session 15b: hub + tire carcass stiffened to vanilla 18"/19" road-wheel levels (old DOCS-example values were ~half of
    # vanilla, causing the rear rim+tire to flex/wobble laterally under 1208 Nm/wheel instant EV torque).
    # Pressures: factory BMW i3 33 psi front / 41 psi rear (2.3 / 2.8 bar).
    # Grip: tuned to modern standard road compound (vanilla 17x7/18x8 standard: noLoad 1.39-1.41, slope 0.00015-0.00016, full 0.50).
    psi = 33 if F else 41
    side_k = int(round(psi * 950))
    W('{"hasTire":true,"disableMeshBreaking":false,"disableHubMeshBreaking":false},')
    W(f'{{"radius":{TIRE_R:.4f},"tireWidth":0.155,"hubRadius":{RIM_R:.4f},"hubWidth":0.160,"wheelOffset":0,"numRays":{12 if robust else 16}}},')
    W('{"hubTreadBeamSpring":901000,"hubTreadBeamDamp":10,"hubPeripheryBeamSpring":901000,"hubPeripheryBeamDamp":10},')
    W('{"hubSideBeamSpring":1101000,"hubSideBeamDamp":10,"hubBeamDeform":40000,"hubBeamStrength":78000},')
    W(f'{{"hubWeight":{WHEEL_HUB_KG},"tireWeight":{WHEEL_TIRE_KG},"hubNodeMaterial":"|NM_METAL","hubFrictionCoef":0.5}},')
    reinf = 'false' if robust else 'true'
    W(f'{{"enableTireReinfBeams":false,"enableTireLbeams":true,"enableTireSideReinfBeams":false,"enableTreadReinfBeams":{reinf},"enableTirePeripheryReinfBeams":{reinf}}},')
    W(f'{{"wheelSideBeamSpring":{side_k},"wheelSideBeamDamp":25,"wheelSideBeamSpringExpansion":421000,"wheelSideBeamDampExpansion":35}},')
    W('{"wheelSideTransitionZone":0.09,"wheelSideBeamPrecompression":0.985},')
    W('{"wheelReinfBeamSpring":31000,"wheelReinfBeamDamp":190,"wheelReinfBeamDampCutoffHz":500,"wheelReinfBeamPrecompression":0.98},')
    W('{"wheelTreadBeamSpring":60000,"wheelTreadBeamDamp":75,"wheelTreadBeamDampCutoffHz":500,"wheelTreadBeamPrecompression":0.98},')
    W('{"wheelTreadReinfBeamSpring":151000,"wheelTreadReinfBeamDamp":60,"wheelTreadReinfBeamDampCutoffHz":500,"wheelTreadReinfBeamPrecompression":0.98},')
    W('{"wheelPeripheryBeamSpring":50000,"wheelPeripheryBeamDamp":35,"wheelPeripheryBeamDampCutoffHz":500,"wheelPeripheryBeamPrecompression":0.98},')
    W('{"wheelPeripheryReinfBeamSpring":121000,"wheelPeripheryReinfBeamDamp":35,"wheelPeripheryReinfBeamDampCutoffHz":500,"wheelPeripheryReinfBeamPrecompression":0.98},')
    W(f'{{"nodeMaterial":"|NM_RUBBER","triangleCollision":false,"pressurePSI":{psi},"dragCoef":5}},')
    W('{"frictionCoef":1.0,"slidingFrictionCoef":1.0,"stribeckVelMult":1.2,"treadCoef":0.7,"noLoadCoef":1.40,"loadSensitivitySlope":0.00016,"fullLoadCoef":0.50,"softnessCoef":0.7},')
    W('{"wheelSideBeamDeform":22000,"wheelSideBeamStrength":28000,"wheelTreadBeamDeform":14000,"wheelTreadBeamStrength":18000,"wheelPeripheryBeamDeform":55000,"wheelPeripheryBeamStrength":55000},')
    bt = 1500 if F else 800
    # Session 12 (Phase A tuning): brake disc sizes per dossier S21 (Brembo catalogue, Medium-High confidence).
    # Front: 280x20 mm vented, single-piston 54 mm caliper -> realistic max brake torque ~1500 Nm at full pedal.
    # Rear: 280x10 mm solid (was 260 mm in v10; dossier says 280 mm), single-piston 34 mm caliper -> ~800 Nm.
    # Brake torque values stay as v10 (they are max-at-pedal, not constant; realistic per Brembo calc).
    bt = 1500 if F else 800
    bt_type = '"vented-disc"' if F else '"disc"'
    bt_vent = 1.0 if F else 0.5
    if v['brakes']:
        W(f'{{"brakeTorque":{bt},"brakeInputSplit":1,"brakeSplitCoef":1,"parkingTorque":{0 if F else 700},"brakeSpring":125}},')
        # brakeType: front "vented-disc", rear "disc" (solid). Both 280 mm diameter.
        W(f'{{"enableBrakeThermals":true,"brakeDiameter":0.28,"brakeMass":{4.0 if F else 3.0},"brakeType":{bt_type},"rotorMaterial":"steel","brakeVentingCoef":{bt_vent},"squealCoefNatural":0,"squealCoefLowSpeed":0}},')
    else:
        W('{"brakeTorque":0,"brakeInputSplit":1,"brakeSplitCoef":1,"parkingTorque":0,"brakeSpring":125,"enableBrakeThermals":false},')
    W('{"enableABS":true,"absSlipRatioTarget":0.15},')
    W('{"selfCollision":false,"collision":true},')
    for s_, tag, wd in (('r','R',1),('l','L',-1)):
        N = names[s_]; nm_ = ('F' if F else 'R')+tag
        if F: extra = f',{{"steerAxisUp:":"{N["ku"]}","steerAxisDown:":"{N["kb"]}"}}'
        elif v['torque']:
            # Session 10 fix (F.2): wheel reaction now spans 3 different structures --
            #   torqueCoupling = rtra  (transaxle node in bmwi3_motor_R, anchored to the body via soft+stiff mounts)
            #   torqueArm      = rdiff (differential casing in bmwi3_differential_R)
            #   torqueArm2     = rx1l/rx1r (rear cross-member of the body structure, behind the rear axle)
            # Projected triangle area ~447 cm2 (4.8x eSBR reference 93 cm2). Nodes cannot collapse under load
            # because each sits on a different rigid body (transaxle, diff, chassis) -- matches eSBR rear topology.
            extra = f',{{"torqueCoupling:":"rtra","torqueArm:":"rdiff","torqueArm2:":"rx1{s_}"}}'
        else:
            extra = ''   # DOCS: without torqueCoupling/torqueArm no drivetrain torque reaction is generated
        W(f'{{"axleBeams":[]}},')
        W(f'["{nm_}","wheel_{nm_}","tire_{nm_}","{N["n_out"]}","{N["n_in"]}",9999,"{N["kc"]}",{wd}{extra}],')
    W('{"selfCollision":true},')
    for k_ in ('brakeTorque','parkingTorque'): W(f'{{"{k_}":0}},')
    W('{"enableBrakeThermals":false},')
    w('    ],')
    if not F and v['shafts']:
        w('    "powertrain":[["type","name","inputName","inputIndex"],')
        for t_ in ('L','R'):
            w(f'        ["shaft","spindleR{t_}","wheelaxleR{t_}",1,{{"connectedWheel":"R{t_}","uiName":"Rear {"Left" if t_=="L" else "Right"} Axle","friction":1.22,"dynamicFriction":0.0031,"electricsName":"wheelaxleR{t_}"}}],')
        w('    ],')
    w('},')

# Session 12 (Phase A #4): Swaybar (anti-roll bar) generator.
# Pattern from eSBR (sbr_suspension_F.jbeam lines 637-692, sbr_suspension_R.jbeam lines 773-826).
# Each swaybar part has:
#   - 2 end nodes (arbf{l/r} / arbr{l/r}) at the bar's Y, X=+/-0.45, Z=0.25 (just above chassis floor)
#   - 1 torsionbars entry: twists about a chassis-side lateral axis (fx2l-fx2r front, rs1l-rs1r rear)
#   - 4 rigid beams: bar end to torsion-axis node (same side) + cross-brace (so bar can only twist, not translate)
#   - 2 drop-link beams: bar end to shock bottom (sb) on the same side (transmits motion from lower arm)
# Real i3 bar diameters (dossier S26 / Report A, Low confidence): front 25 mm, rear 19 mm.
# SBR torsionbar stiffness lookup table (from sbr_suspension_F.jbeam lines 664-673, rear 800-807):
#   Front: 23mm=1933, 24mm=2292, 25mm=2699, 26mm=3157, 27mm=3762, 28mm=4246
#   Rear:  17mm=1822, 18mm=2290, 19mm=2843, 20mm=3491, 21mm=4243, 22mm=5110, 23mm=6105, 24mm=7238
# For BMW i3 base: front 25 mm -> 2699 Nm/rad, rear 19 mm -> 2843 Nm/rad.
SWAYBAR_SPRING_F = 2699   # 25 mm front bar (dossier Report A, Low confidence)
SWAYBAR_SPRING_R = 2843   # 19 mm rear bar (dossier Report A, Low confidence)
SWAYBAR_LEVER = 0.185     # [m] bar arm length the two rates above were taken for
SWAYBAR_NODE_KG = 2.5     # per bar end node, ESTIMATE (SBR uses 1.8 front / 1.5 rear); bumped from 1.5 for integrator stability with 2.5 MN/m rigid beams

def emit_swaybar(w, d, axle, names):
    F = d['F']; p = 'f' if F else 'r'
    y0 = d['y0']
    # Torsion axis: the lower cross-member of the body structure nearest the axle.
    axis_l, axis_r = ('fx2l', 'fx2r') if F else ('rs1l', 'rs1r')
    # Bar end nodes: at X = +/-0.45 (just inboard of lower arm at X=0.42), on the axle line, Z = 0.25
    bar_end_l = ( 0.45, y0, 0.25)
    bar_end_r = (-0.45, y0, 0.25)
    # Drop link target: shock bottom (sb) on the same side
    sb_l = names['l']['sb']   # e.g., 'fsbl' or 'rsbl'
    sb_r = names['r']['sb']
    # The bar rates assume a SWAYBAR_LEVER long arm; scale so the rate at the bar end stays the same for the real arm.
    lever = math.hypot(bar_end_l[1]-BODY_NODES[axis_l][1], bar_end_l[2]-BODY_NODES[axis_l][2])
    spring = round((SWAYBAR_SPRING_F if F else SWAYBAR_SPRING_R) * (lever/SWAYBAR_LEVER)**2)
    w(f'"bmwi3_swaybar_{axle}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"BMW i3 {"front" if F else "rear"} sway bar (dossier 25mm F / 19mm R, Low confidence)","value":300}},')
    w(f'    "slotType":"bmwi3_swaybar_{axle}",')
    w('    // Session 12 (Phase A #4): pattern from eSBR sbr_suspension_F/R.jbeam swaybar parts. Torsionbar + drop links + rigid mounts.')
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
    w(f'        // drop links: bar end to shock bottom ({"front lower arm" if F else "rear lower arm"})')
    w(f'        ["arb{p}l","{sb_l}",{{"name":"arb_link_{axle}L","vkTag":"arb_link_{axle}L"}}],')
    w(f'        ["arb{p}r","{sb_r}",{{"name":"arb_link_{axle}R","vkTag":"arb_link_{axle}R"}}],')
    w('        // rigid beams: lock bar end to chassis mount (same side) + cross-brace so the bar can only twist, not translate')
    w(f'        ["arb{p}l","{axis_l}"],')
    w(f'        ["arb{p}r","{axis_r}"],')
    w(f'        ["arb{p}l","{axis_r}"],')
    w(f'        ["arb{p}r","{axis_l}"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('    ],')
    w('},')

if __name__ == '__main__':
    budget = dict(wheel_kg_each=WHEEL_HUB_KG+WHEEL_TIRE_KG, axles={})
    rep = []
    tot_m = 4*(WHEEL_HUB_KG+WHEEL_TIRE_KG); tot_mom = 2*(WHEEL_HUB_KG+WHEEL_TIRE_KG)*(Y_F+Y_R); tot_z = 4*(WHEEL_HUB_KG+WHEEL_TIRE_KG)*HUB_Z
    for ax in 'FR':
        d = build_axle(ax); r = write_axle(d, ax)
        tot_m += r['mass']; tot_mom += r['moment']; tot_z += r['zmoment']
        # Session 12 (Phase A #4): swaybar mass is added per-axle (2 nodes * SWAYBAR_NODE_KG each)
        sb_mass = 2 * SWAYBAR_NODE_KG
        tot_m += sb_mass
        sb_y = Y_F if ax == 'F' else Y_R
        tot_mom += sb_mass * sb_y
        tot_z += sb_mass * 0.25  # all swaybar nodes at Z=0.25
        budget['axles'][ax] = r
        rep.append((ax, d, r))
    budget.update(suspension_and_wheel_mass_kg=tot_m, y_moment=tot_mom, z_moment=tot_z, cg_target_z=CG_Z_TARGET, target_kg=M_TARGET, front_frac=FRONT_FRAC,
                  cg_target_y=Y_F+(1-FRONT_FRAC)*WB)
    json.dump(budget, open(f"{OUT}/mass_budget.json",'w'), indent=1)
    for ax, d, r in rep:
        print(f"== axle {ax}: nodes {r['nodes']} (per file), beams {r['beams']}, mass {r['mass']:.1f} kg (+{2*(WHEEL_HUB_KG+WHEEL_TIRE_KG):.0f} kg wheels)")
        print(f"   motion ratio {d['MR']:.3f}  sprung/corner {d['sprung']:.1f} kg  wheel rate {d['kw']:.0f} N/m  wheel damp {d['cw']:.0f} Ns/m")
        print(f"   spring {d['k_spring']:.0f} N/m  damper {d['c_spring']:.0f} Ns/m  preload range {d['preload_range']*1000:.1f} mm")
        print(f"   bump-steer residual (sum toe^2 deg^2 over +-40/80 mm): {d['bump_obj']:.4f}   rk={np.round(d['rk'],3)}")
        for s in d['sweep']: print(f"     dz {s['dz']*1000:+4.0f} mm: toe {s['toe']:+.3f} deg  camber {s['camber']:+.3f} deg  spring dL {s['dL']*1000:+.1f} mm  solver_ok={s['ok']}")
        if ax=='F': print('   steering-arm candidates (score,dy,ack%,bump,f):',[tuple(round(v,3) for v in c) for c in d['ks_candidates']])
        if ax=='F': print(f"   steering: hydro factor {d['steer_factor']:.4f}  outer {d['steer_outer']:.1f} deg  inner {d['steer_inner']:.1f} deg  ideal-Ackermann inner {d['ack_ideal_inner']:.1f}  Ackermann {d['ack_pct']:.0f}%  steeringWheelLock {d['wheel_lock']}")
    print(f"suspension+wheels total {tot_m:.1f} kg; CG-target y {budget['cg_target_y']:.4f} m")
