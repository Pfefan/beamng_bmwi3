#!/usr/bin/env python3
"""Static sanity checks over a set of JBeam files (default slot chain, starting at the slotType "main" part).
Usage: validate_jbeam.py [--pc config.pc] bmwi3_chassis.jbeam bmwi3_suspension_F.jbeam bmwi3_suspension_R.jbeam ...
With --pc the slot chain follows the config's parts map instead of the slot defaults.
Checks syntax, slot chain, node/beam/hydro/pressureWheels references, duplicates, zero-length beams, ref-node alignment,
triangle winding, mass + CG + axle load split, wheel/body clearance, explicit-integrator beam stability heuristic.
Does NOT prove the game loads/spawns/drives the vehicle. Heuristic thresholds are ESTIMATE."""
import sys, math
from jbeam_common import load, load_pc, walk_chain
DT = 0.0005          # assumed physics step (ESTIMATE; real BeamNG step not verified)
# Stability limits calibrated on the vanilla SBR4 (same metrics: network 1.84, damping 1.59, worst single beam 1.43).
MAX_BEAM_WDT, MAX_NETWORK_WDT, MAX_NETWORK_CDT = 1.3, 1.6, 1.3
ok = True; warns = 0
def bad(m):
    global ok; ok = False; print('FAIL', m)
def warn(m):
    global warns; warns += 1; print('WARN', m)
args = sys.argv[1:]; PC = None
if '--pc' in args:
    i = args.index('--pc'); PC = args[i+1]; del args[i:i+2]
parts = {}
for fn in args:
    try: d = load(fn)
    except Exception as e: bad(f'{fn}: JSON parse error {e}'); continue
    for pn, p in d.items():
        if pn in parts: bad('duplicate part name ' + pn)
        parts[pn] = p
# ---- slot chain
if PC: print('config:', PC)
chain = walk_chain(parts, load_pc(PC), bad)
slot_types = {r[0] for p in parts.values() for r in p.get('slots', [])[1:] if isinstance(r, list)} | {'main'}
for n in parts:
    if n in chain: continue
    if parts[n].get('slotType') in slot_types: print(f'info: part {n} (slotType {parts[n].get("slotType")}) not used by this configuration')
    else: warn(f'part {n} (slotType {parts[n].get("slotType")}) fits no slot offered by any loaded part')
print('slot chain:', ' -> '.join(chain))
# ---- nodes
N = {}; M = {}; group = {}
def numeric(v): return isinstance(v, (int, float))
for pn in chain:
    p = parts[pn]; st = {}
    for r in p.get('nodes', [])[1:]:
        if isinstance(r, dict): st.update(r); continue
        n = r[0]
        if n in N: bad(f'duplicate node {n} (part {pn})')
        opts = dict(st)
        if len(r) > 4 and isinstance(r[4], dict): opts.update(r[4])
        N[n] = tuple(r[1:4]); M[n] = opts.get('nodeWeight', 0) or 0; group[n] = pn
        if not M[n]: warn(f'node {n} has no nodeWeight')
# ---- beams / hydros
SK = []   # (a,b,k)
seen_global = set()
for pn in chain:
    p = parts[pn]
    for sec in ('beams', 'hydros'):
        st = {}
        for r in p.get(sec, [])[1:]:
            if isinstance(r, dict): st.update(r); continue
            a, b = r[0], r[1]; opts = dict(st)
            if len(r) > 2 and isinstance(r[2], dict): opts.update(r[2])
            if a not in N or b not in N: bad(f'{pn}.{sec}: beam ref {a},{b}'); continue
            L = math.dist(N[a], N[b])
            if L < 1e-4: bad(f'{pn}.{sec}: zero-length beam {a},{b}')
            if 'BOUNDED' in str(opts.get('beamType', '')) and numeric(opts.get('beamLimitSpring', 0)) and opts.get('beamLimitSpring', 0) > 0:
                pre = opts.get('beamPrecompression', 1.0) if numeric(opts.get('beamPrecompression', 1.0)) else 1.0
                pr_raw = opts.get('precompressionRange')
                rest = (L + pr_raw) if numeric(pr_raw) else L * pre
                sb = opts.get('shortBoundRange') if numeric(opts.get('shortBoundRange')) else (opts.get('beamShortBound', 1.0) if numeric(opts.get('beamShortBound', 1.0)) else 1.0) * rest
                lb = opts.get('longBoundRange') if numeric(opts.get('longBoundRange')) else (opts.get('beamLongBound', 1.0) if numeric(opts.get('beamLongBound', 1.0)) else 1.0) * rest
                if L < rest - sb - 0.02 or L > rest + lb + 0.02:
                    bad(f'{pn}.{sec}: bounded beam {a}-{b} spawns outside hard limits (L0={L:.3f}m vs [{rest-sb:.3f}, {rest+lb:.3f}]m, limitSpring={opts.get("beamLimitSpring")})')
            key = (sec, tuple(sorted((a, b))))
            # DOCS: deformGroup beams, beamSpring 0 beams and BOUNDED beams may share a node pair without a duplicate error
            dup_ok = opts.get('deformGroup') or opts.get('beamSpring', 4300000) == 0 or 'BOUNDED' in str(opts.get('beamType', ''))
            if key in seen_global and not dup_ok: bad(f'{pn}.{sec}: duplicate beam {a},{b}')
            seen_global.add(key)
            k = opts.get('beamSpring', 4300000)
            if sec == 'hydros':
                if abs(opts.get('factor', 0)) <= 0: bad(f'hydro {a},{b} has no factor')
            SK.append((a, b, k, L, sec))
# stability heuristic: explicit integrator needs dt*sqrt(k/mu)<~1 (mu = reduced mass of the two nodes). Conservative (single beam).
worst = 0
for a, b, k, L, sec in SK:
    ma, mb = M[a], M[b]
    if ma <= 0 or mb <= 0: continue
    mu = ma*mb/(ma+mb); r = DT*math.sqrt(k/mu); worst = max(worst, r)
    if r > MAX_BEAM_WDT: warn(f'beam {a}-{b} k={k:.2e} mu={mu:.2f} dt*sqrt(k/mu)={r:.2f} > {MAX_BEAM_WDT} (ESTIMATE heuristic)')
print('stability heuristic worst dt*sqrt(k/mu) = %.2f' % worst)
# ---- triangles + refNodes (any part that has them)
for pn in chain:
    p = parts[pn]
    if 'refNodes' in p:
        rn = p['refNodes'][1]; ref, back, left, up = [N[n] for n in rn]
        al = lambda a, b, ax: all(abs(a[i]-b[i]) < 1e-6 for i in range(3) if i != ax)
        if not al(ref, back, 1) or back[1] <= ref[1]: bad('refNodes back: not directly behind ref (+Y)')
        if not al(ref, left, 0) or left[0] <= ref[0]: bad('refNodes left: not directly left of ref (+X)')
        if not al(ref, up, 2) or up[2] <= ref[2]: bad('refNodes up: not directly above ref (+Z)')
    if 'triangles' in p:
        pts = [N[n] for rr in p['triangles'][1:] if isinstance(rr, list) for n in rr[:3] if n in N]
        zs = [q[2] for q in pts]; cz = (max(zs)+min(zs))/2; bt = 0
        for rr in p['triangles'][1:]:
            if not isinstance(rr, list): continue
            missing = False
            for n in rr[:3]:
                if n not in N: bad('tri ref ' + n); missing = True
            if missing: continue
            a, b, c = [N[n] for n in rr[:3]]
            u = [b[i]-a[i] for i in range(3)]; v = [c[i]-a[i] for i in range(3)]
            nn = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
            m = [(a[0]+b[0]+c[0])/3, (a[1]+b[1]+c[1])/3, (a[2]+b[2]+c[2])/3-cz]
            if sum(nn[i]*m[i] for i in range(3)) <= 0: bt += 1
        if bt: bad(f'{bt} triangles face inward')
# ---- torsionbars (Session 12: swaybars / steering column rigidity)
# Pattern: ["id1:","id2:","id3:","id4:"], {opts}, ["end1","axis1","axis2","end2", {vkTag}]
# id1/id4 are the bar end nodes; id2/id3 define the twist axis (chassis-side nodes). All 4 must exist.
for pn in chain:
    p = parts[pn]
    for r in p.get('torsionbars', [])[1:]:
        if isinstance(r, dict): continue
        if not isinstance(r, list) or len(r) < 4: bad(f'{pn}.torsionbars: malformed row {r}'); continue
        nodes_in_row = [n for n in r[0:4] if isinstance(n, str)]
        if len(nodes_in_row) != 4: bad(f'{pn}.torsionbars: expected 4 node refs, got {nodes_in_row}'); continue
        for n in nodes_in_row:
            if n not in N: bad(f'{pn}.torsionbars: node {n} missing')
# ---- props (Session 12: steering wheel, etc.)
# Pattern: ["func","mesh","idRef:","idX:","idY:","baseRotation","rotation","translation","min","max","offset","multiplier"]
# Only check that the referenced nodes exist; props themselves don't have physics.
for pn in chain:
    p = parts[pn]
    for r in p.get('props', [])[1:]:
        if isinstance(r, dict): continue
        if not isinstance(r, list) or len(r) < 5: continue
        # row[2], row[3], row[4] are idRef, idX, idY (node names)
        for n in r[2:5]:
            if isinstance(n, str) and n not in N: bad(f'{pn}.props: node {n} missing')
    for r in p.get('triggers2', [])[1:]:
        if not isinstance(r, list) or len(r) < 4: continue
        for n in r[1:4]:
            if isinstance(n, str) and n not in N: bad(f'{pn}.triggers2: node {n} missing')
    for c in p.get('controller', [])[1:]:
        if not isinstance(c, list) or c[0] != 'advancedCouplerControl' or len(c) < 2 or not isinstance(c[1], dict):
            continue
        cname = c[1].get('name', '')
        cfg = p.get(cname, {})
        if not isinstance(cfg, dict) or not cfg.get('couplerNodes'):
            bad(f'{pn}: advancedCouplerControl "{cname}" missing couplerNodes'); continue
        hdr = cfg['couplerNodes'][0]
        for row in cfg['couplerNodes'][1:]:
            if not isinstance(row, list): continue
            for col in ('cid1', 'cid2', 'forceCid1', 'forceCid2'):
                if col in hdr:
                    idx = hdr.index(col)
                    if idx < len(row) and isinstance(row[idx], str) and row[idx] not in N:
                        bad(f'{pn}.{cname}: {col} node {row[idx]} missing')
        for sn in cfg.get('soundNode:', []):
            if isinstance(sn, str) and sn not in N:
                bad(f'{pn}.{cname}: soundNode {sn} missing')

# ---- flexbodies (Session 13: body mesh)
# Build a set of all group names declared in any part's nodes section
all_groups = set()
for pn in chain:
    for r in parts[pn].get('nodes', [])[1:]:
        if isinstance(r, dict) and 'group' in r:
            if r['group']:
                all_groups.add(r['group'])
    for r in parts[pn].get('pressureWheels', [])[1:]:
        if isinstance(r, list): all_groups.update(r[1:3])     # hubGroup and tire group are created by the wheel
for pn in chain:
    p = parts[pn]
    fb_rows = p.get('flexbodies', [])[1:]
    for r in fb_rows:
        if isinstance(r, dict): continue
        if not isinstance(r, list) or len(r) < 2: continue
        if r[0] == 'mesh' and r[1] == '[group]:': continue
        if isinstance(r[1], list):
            for grp in r[1]:
                if grp not in all_groups:
                    warn(f'{pn}.flexbodies: group "{grp}" not declared in any nodes section')
# ---- pressure wheels

W = {}; wheel_mass = 0; st = {}
for pn in chain:
    for r in parts[pn].get('pressureWheels', [])[1:]:
        if isinstance(r, dict): st.update(r); continue
        opts = dict(st)
        if len(r) > 8 and isinstance(r[8], dict): opts.update(r[8])
        name, hubg, grp, n1, n2, ns, narm, wdir = r[:8]
        for n in (n1, n2, narm) + tuple(v for k, v in opts.items() if k.endswith(':') and isinstance(v, str)):
            if n not in N: bad(f'wheel {name}: node {n} missing')
        for k in ('steerAxisUp:', 'steerAxisDown:'):
            if k in opts and opts[k] not in N: bad(f'wheel {name}: {k} {opts[k]} missing')
        if name in W: bad('duplicate wheel ' + name)
        if n1 in N and n2 in N:
            W[name] = dict(n1=n1, n2=n2, o=opts, c=[(N[n1][i]+N[n2][i])/2 for i in range(3)], w=math.dist(N[n1], N[n2]))
            if N[n1][0]*N[n2][0] > 0 and abs(N[n1][0]) <= abs(N[n2][0]): warn(f'wheel {name}: node1 should be the OUTER axle node (project convention, wheelDir sign UNKNOWN)')
        wheel_mass += (opts.get('hubWeight', 0) or 0) + (opts.get('tireWeight', 0) or 0)
        if (opts.get('radius') or 0) <= (opts.get('hubRadius') or 0): bad(f'wheel {name}: radius <= hubRadius')
        if opts.get('numRays', 10) % 2: bad(f'wheel {name}: numRays odd')
print('wheels:', sorted(W))
if W and 'bmwi3_DSE_ABS' in chain:
    for k_, w_ in W.items():
        if not w_['o'].get('enableABS'):
            bad(f'wheel {k_}: bmwi3_DSE_ABS loaded but enableABS not inherited')
# ---- mass / CG
mn = sum(M.values()); tot = mn + wheel_mass
wm = {nm: (w['o'].get('hubWeight', 0) or 0)+(w['o'].get('tireWeight', 0) or 0) for nm, w in W.items()}
cgy = (sum(M[n]*N[n][1] for n in N) + sum(wm[k]*W[k]['c'][1] for k in W))/tot
cgz = (sum(M[n]*N[n][2] for n in N) + sum(wm[k]*W[k]['c'][2] for k in W))/tot
print('mass: nodes %.1f kg + wheels %.1f kg = %.1f kg' % (mn, wheel_mass, tot))
if W and not all(k in W for k in ('FL','FR','RL','RR')): bad('missing wheel(s): need FL FR RL RR'); W = {}
if W:
    yf = sum(W[k]['c'][1] for k in W if k[0] == 'F')/2; yr = sum(W[k]['c'][1] for k in W if k[0] == 'R')/2
    wb = yr-yf; front = 100*(yr-cgy)/wb
    print('wheelbase %.3f m, CG y %.3f m, CG z %.3f m, front share %.1f%% (target 48)' % (wb, cgy, cgz, front))
    if abs(wb-2.570) > 0.005: bad('wheelbase != 2.570')
    if abs(front-48) > 0.7: warn('front weight share off target by %.2f' % (front-48))
    if abs(tot-1270) > 5: warn('total mass %.1f differs from 1270 target' % tot)
    tf = abs(W['FL']['c'][0]-W['FR']['c'][0]); tr = abs(W['RL']['c'][0]-W['RR']['c'][0])
    print('track F %.4f R %.4f (targets 1.571 / 1.576)' % (tf, tr))
    if abs(tf-1.571) > 0.002 or abs(tr-1.576) > 0.002: bad('track width off target')
    # clearance between tire volume and non-suspension nodes
    mind = 9
    for k, w in W.items():
        R = w['o'].get('radius', 0.35); hw = (w['o'].get('tireWidth', 0.155))/2
        for n in N:
            if group[n].startswith('bmwi3_suspension') or group[n].startswith('bmwi3_wheel'): continue
            dx = abs(N[n][0]-w['c'][0]); r = math.hypot(N[n][1]-w['c'][1], N[n][2]-w['c'][2])
            if dx < hw+0.02 and r < R+0.02: bad(f'chassis node {n} inside wheel {k} envelope')
            mind = min(mind, math.hypot(max(dx-hw, 0), max(r-R, 0)) if (r > R or dx > hw) else 0)
    print('min chassis-node to tire clearance %.3f m' % mind)
    lowest = min(w['c'][2]-w['o'].get('radius', 0.35) for w in W.values())
    print('lowest tire point z = %.4f m (ground target %.4f m)' % (lowest, 0.111))

# ---- explicit-integrator stability of the whole node network (needs numpy; ESTIMATE heuristic, dt assumed)
try:
    import numpy as np
    names = list(N); ix = {n_: i for i, n_ in enumerate(names)}; nn_ = len(names)
    Mm = dict(M)
    for k_, w_ in W.items():
        for n_ in (w_['n1'], w_['n2']): Mm[n_] += wm[k_]/2
    Kx = np.zeros((3*nn_, 3*nn_)); Cx = np.zeros((3*nn_, 3*nn_))
    for pn in chain:
        for sec in ('beams', 'hydros'):
            st = {}
            for r in parts[pn].get(sec, [])[1:]:
                if isinstance(r, dict): st.update(r); continue
                o = dict(st)
                if len(r) > 2 and isinstance(r[2], dict): o.update(r[2])
                a, b = r[0], r[1]
                if a not in N or b not in N: continue
                dvec = np.array(N[b])-np.array(N[a]); u = dvec/np.linalg.norm(dvec); Pm = np.outer(u, u)
                kk = o.get('beamSpring', 4300000)
                cc = max(o.get(key_, 0) or 0 for key_ in ('beamDamp', 'beamDampRebound', 'beamDampFast', 'beamDampReboundFast')) if 'beamDamp' in o else 580
                for (i, j, s_) in ((ix[a], ix[a], 1), (ix[b], ix[b], 1), (ix[a], ix[b], -1), (ix[b], ix[a], -1)):
                    Kx[3*i:3*i+3, 3*j:3*j+3] += s_*kk*Pm; Cx[3*i:3*i+3, 3*j:3*j+3] += s_*cc*Pm
    mi = np.repeat(1/np.array([Mm[x] for x in names]), 3); Ms = np.diag(np.sqrt(mi))
    kw, kv = np.linalg.eigh(Ms@Kx@Ms); cw, cv = np.linalg.eigh(Ms@Cx@Ms)
    wdt = DT*math.sqrt(max(kw[-1], 0.0)); cdt = DT*max(cw[-1], 0.0)
    print('network (no wheel internals): omega*dt = %.2f, damping c*dt/m = %.2f (explicit limit ~2; vanilla SBR4 1.84 / 1.59)' % (wdt, cdt))
    def _top_mode_nodes(vec, k=3):
        p = np.sum(vec.reshape(nn_, 3)**2, axis=1)
        return ', '.join(f'{names[i]}({Mm[names[i]]:.2f}kg,{p[i]*100:.0f}%)' for i in np.argsort(-p)[:k] if p[i] > 0.02)
    if wdt > MAX_NETWORK_WDT:
        warn('network omega*dt %.2f > %.1f  [top nodes: %s]' % (wdt, MAX_NETWORK_WDT, _top_mode_nodes(kv[:, -1])))
    if cdt > MAX_NETWORK_CDT:
        warn('network damping c*dt/m %.2f > %.1f  [top nodes: %s]' % (cdt, MAX_NETWORK_CDT, _top_mode_nodes(cv[:, -1])))
except ImportError:
    print('numpy not available: network stability check skipped')
# ---- pressure-wheel internal nodes (approximate: node mass = hubWeight|tireWeight / (2*numRays))
for k_, w_ in W.items():
    o = w_['o']; rays = o.get('numRays', 10)*2
    mh = (o.get('hubWeight') or 0)/rays; mt = (o.get('tireWeight') or 0)/rays
    for key, mass in (('hubSideBeamSpring', mh), ('hubTreadBeamSpring', mh), ('hubPeripheryBeamSpring', mh), ('wheelSideBeamSpringExpansion', mt),
                      ('wheelTreadBeamSpring', mt), ('wheelPeripheryBeamSpring', mt), ('wheelReinfBeamSpring', mt), ('wheelTreadReinfBeamSpring', mt), ('wheelPeripheryReinfBeamSpring', mt)):
        if key in o and mass > 0:
            r_ = DT*math.sqrt(o[key]/mass)
            if r_ > 0.9: warn(f'wheel {k_}: {key}={o[key]} on ~{mass:.3f} kg nodes: omega*dt={r_:.2f} > 0.9')

# ---- powertrain graph (SAMPLE_REFERENCE/DOCS-derived rules; static only)
dev = {}; 
for pn in chain:
    p = parts[pn]
    for r in p.get('powertrain', [])[1:]:
        if not isinstance(r, list): continue
        t_, n_, inp, idx = r[:4]
        if n_ in dev: bad('duplicate powertrain device ' + n_)
        dev[n_] = (t_, inp, idx, pn)
for n_, (t_, inp, idx, pn) in dev.items():
    if inp != 'dummy' and inp not in dev: bad(f'powertrain {n_}: input device {inp} missing')
    if t_ in ('electricMotor', 'differential', 'shaft'):
        pass
wheel_names = set(W)
for pn in chain:
    for r in parts[pn].get('powertrain', [])[1:]:
        if isinstance(r, list) and len(r) > 4 and isinstance(r[4], dict) and 'connectedWheel' in r[4]:
            if r[4]['connectedWheel'] not in wheel_names: bad(f'shaft {r[1]}: connectedWheel {r[4]["connectedWheel"]} not a wheel')
# every wheel that has torque-reaction keys must have a shaft driving it
driven = {r[4]['connectedWheel'] for pn in chain for r in parts[pn].get('powertrain', [])[1:] if isinstance(r, list) and len(r) > 4 and isinstance(r[4], dict) and 'connectedWheel' in r[4]}
for k_ in W:
    has_tc = any(kk.startswith('torqueCoupling') for kk in W[k_]['o'])
    if has_tc and k_ not in driven: bad(f'wheel {k_} has torqueCoupling but no shaft drives it')
    if k_ in driven and not has_tc: warn(f'wheel {k_} is driven but has no torqueCoupling (no drivetrain torque reaction)')
# motors: torque table covers maxRPM, energyStorage exists, reaction nodes exist
es = {}
for pn in chain:
    for r in parts[pn].get('energyStorage', [])[1:]:
        if isinstance(r, list): es[r[1]] = (r[0], pn)
for n_, (t_, inp, idx, pn) in dev.items():
    if t_ == 'electricMotor':
        cfg = parts[pn].get(n_, {}); tq = cfg.get('torque', [])[1:]
        if not tq or tq[0][0] != 0 or tq[-1][0] < cfg.get('maxRPM', 0): bad(f'motor {n_}: torque table must start at 0 rpm and reach maxRPM')
        if cfg.get('energyStorage') not in es: bad(f'motor {n_}: energyStorage {cfg.get("energyStorage")} missing')
        for nn in cfg.get('torqueReactionNodes:', []):
            if nn not in N: bad(f'motor {n_}: torque reaction node {nn} missing')
        pk = max(t[1]*t[0] for t in tq)*math.pi/30/1000
        print('motor %s: peak torque %d Nm, peak power %.1f kW (target 125), maxRPM %s' % (n_, max(t[1] for t in tq), pk, cfg.get('maxRPM')))
for pn in chain:
    vc = parts[pn].get('vehicleController')
    if vc:
        for m_ in vc.get('motorNames', []):
            if m_ not in dev: warn(f'vehicleController motorNames lists {m_} (not a device; eSBR also lists absent front motors)')
for n_, (t_, inp, idx, pn) in dev.items():
    if t_ == 'differential':
        gr = parts[chain[0]] and next((parts[c].get(n_, {}).get('gearRatio') for c in chain if 'gearRatio' in parts[c].get(n_, {})), None)
        print('differential %s gearRatio %s (target 9.665)' % (n_, gr))
        if gr is None: bad('differential has no gearRatio')
for nm_, (t_, pn) in es.items():
    for c in chain:
        cfg = parts[c].get(nm_)
        if isinstance(cfg, dict) and t_ == 'electricBattery':
            print('battery %s: %.1f kWh (usable target 37.9)' % (nm_, cfg.get('batteryCapacity', 0)))
if 'controller' not in parts[chain[0]]: warn('main part has no controller section (game log: dummy controller added)')

# ---- torque-reaction geometry: coupling, arm, arm2 must NOT be collinear (DOCS wheel page); arms should be well apart
for k_, w_ in W.items():
    o = w_['o']
    if 'torqueCoupling:' in o and 'torqueArm:' in o and 'torqueArm2:' in o:
        c_, a_, b_ = (N[o[k]] for k in ('torqueCoupling:', 'torqueArm:', 'torqueArm2:'))
        u = [a_[i]-c_[i] for i in range(3)]; v2 = [b_[i]-c_[i] for i in range(3)]
        nu = math.sqrt(sum(x*x for x in u)); nv = math.sqrt(sum(x*x for x in v2))
        cosang = sum(u[i]*v2[i] for i in range(3))/(nu*nv); ang = math.degrees(math.acos(max(-1, min(1, cosang))))
        print('wheel %s torque reaction: arm %.3f m, arm2 %.3f m, angle %.1f deg' % (k_, nu, nv, ang))
        if ang < 30 or ang > 150: bad(f'wheel {k_}: torqueCoupling/torqueArm/torqueArm2 nearly collinear (angle {ang:.1f} deg)')
        if min(nu, nv) < 0.15: warn(f'wheel {k_}: torque arm shorter than 0.15 m')
        # the reaction is a torque about the wheel axle, so the triangle must also be non-degenerate seen along the axle
        ax = [N[w_['n1']][i]-N[w_['n2']][i] for i in range(3)]; la = math.sqrt(sum(x*x for x in ax)); ax = [x/la for x in ax]
        up = [u[i]-sum(u[j]*ax[j] for j in range(3))*ax[i] for i in range(3)]; vp = [v2[i]-sum(v2[j]*ax[j] for j in range(3))*ax[i] for i in range(3)]
        cr = (up[1]*vp[2]-up[2]*vp[1], up[2]*vp[0]-up[0]*vp[2], up[0]*vp[1]-up[1]*vp[0]); area = math.sqrt(sum(x*x for x in cr))/2
        print('wheel %s torque reaction seen along the axle: triangle area %.1f cm2 (eSBR SAMPLE_REFERENCE 93; v4-v6 10)' % (k_, area*1e4))
        if area < 0.004: bad(f'wheel {k_}: torque reaction triangle degenerate seen along the axle ({area*1e4:.1f} cm2 < 40, ESTIMATE threshold)')
# ---- brake coupling geometry: nodeArm (kc) must be well away from the inner axle node (default nodeCoupling)
for k_, w_ in W.items():
    o = w_['o']; narm = None
    for pn in chain:
        for r in parts[pn].get('pressureWheels', [])[1:]:
            if isinstance(r, list) and r[0] == k_: narm = r[6]
    if narm in N:
        d_ = math.dist(N[narm], N[w_['n2']]); bt = o.get('brakeTorque', 0)
        print('wheel %s brake arm distance %.3f m (brakeTorque %s Nm -> %.1f kN on the arm node)' % (k_, d_, bt, bt/d_/1000 if d_ else 0))
        if d_ < 0.15 and bt: warn(f'wheel {k_}: brake nodeArm only {d_:.3f} m from the inner axle node: high reaction force under braking (UNTESTED)')
# ---- check that no chassis selfCollision=true node is trapped right inside a collidable closure triangle (< 20mm)
def _pt_tri_dist(p, a, b, c):
    ab = (b[0]-a[0], b[1]-a[1], b[2]-a[2]); ac = (c[0]-a[0], c[1]-a[1], c[2]-a[2]); ap = (p[0]-a[0], p[1]-a[1], p[2]-a[2])
    dot = lambda u, v: u[0]*v[0] + u[1]*v[1] + u[2]*v[2]
    d1, d2 = dot(ab, ap), dot(ac, ap)
    if d1 <= 0 and d2 <= 0: return math.dist(p, a)
    bp = (p[0]-b[0], p[1]-b[1], p[2]-b[2]); d3, d4 = dot(ab, bp), dot(ac, bp)
    if d3 >= 0 and d4 <= d3: return math.dist(p, b)
    vc = d1*d4 - d3*d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        t = d1 / (d1 - d3); return math.dist(p, (a[0]+t*ab[0], a[1]+t*ab[1], a[2]+t*ab[2]))
    cp = (p[0]-c[0], p[1]-c[1], p[2]-c[2]); d5, d6 = dot(ab, cp), dot(ac, cp)
    if d6 >= 0 and d5 <= d6: return math.dist(p, c)
    vb = d5*d2 - d1*d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        t = d2 / (d2 - d6); return math.dist(p, (a[0]+t*ac[0], a[1]+t*ac[1], a[2]+t*ac[2]))
    va = d3*d6 - d5*d4
    if va <= 0 and (d4-d3) >= 0 and (d5-d6) >= 0:
        t = (d4-d3) / ((d4-d3)+(d5-d6)); return math.dist(p, (b[0]+t*(c[0]-b[0]), b[1]+t*(c[1]-b[1]), b[2]+t*(c[2]-b[2])))
    dn = 1.0 / (va + vb + vc); v_, w_ = vb * dn, vc * dn
    return math.dist(p, (a[0]+ab[0]*v_+ac[0]*w_, a[1]+ab[1]*v_+ac[1]*w_, a[2]+ab[2]*v_+ac[2]*w_))

ch_sc = set()
st_ = {}
for r in parts[chain[0]].get('nodes', [])[1:]:
    if isinstance(r, dict): st_.update(r); continue
    o_ = dict(st_)
    if len(r) > 4 and isinstance(r[4], dict): o_.update(r[4])
    if o_.get('selfCollision', False): ch_sc.add(r[0])
for pn in chain[1:]:
    has_cpl = any(isinstance(c, list) and c[0] == 'advancedCouplerControl' for c in parts[pn].get('controller', [])[1:])
    if not has_cpl: continue
    st_ = {}
    for r in parts[pn].get('triangles', [])[1:]:
        if isinstance(r, dict): st_.update(r); continue
        o_ = dict(st_)
        if len(r) > 3 and isinstance(r[3], dict): o_.update(r[3])
        if o_.get('triangleType', 'NORMALTYPE') == 'NONCOLLIDABLE': continue
        ta, tb, tc = r[0], r[1], r[2]
        if ta not in N or tb not in N or tc not in N: continue
        for nid in ch_sc:
            d = _pt_tri_dist(N[nid], N[ta], N[tb], N[tc])
            if d < 0.025:
                bad(f'{pn}: chassis selfCollision node {nid} is {d*1000:.1f}mm from collidable closure tri ({ta},{tb},{tc})')
# ---- verify 3D hinge triangulation stiffness (min eigenvalue >= 0.25) on every closure hinge node
for pn in chain[1:]:
    has_cpl = any(isinstance(c, list) and c[0] == 'advancedCouplerControl' for c in parts[pn].get('controller', [])[1:])
    if not has_cpl: continue
    c_nodes = {r[0] for r in parts[pn].get('nodes', [])[1:] if isinstance(r, list)}
    for srow in parts[pn].get('slots', [])[1:]:
        if isinstance(srow, list) and len(srow) > 1 and srow[1] in parts:
            c_nodes |= {r[0] for r in parts[srow[1]].get('nodes', [])[1:] if isinstance(r, list)}
    hinge_dirs = {}
    st_ = {}
    for r in parts[pn].get('beams', [])[1:]:
        if isinstance(r, dict): st_.update(r); continue
        o_ = dict(st_)
        if len(r) > 2 and isinstance(r[2], dict): o_.update(r[2])
        if o_.get('beamType', '|NORMAL') != '|NORMAL' or not (numeric(o_.get('beamSpring', 4300000)) and o_.get('beamSpring', 4300000) > 0):
            continue
        a, b = r[0], r[1]
        if (a in c_nodes) != (b in c_nodes) and a in N and b in N:
            hn, an = (a, b) if a in c_nodes else (b, a)
            d = [N[an][i] - N[hn][i] for i in range(3)]
            ln = math.sqrt(sum(v*v for v in d))
            if ln > 1e-4:
                hinge_dirs.setdefault(hn, []).append([v / ln for v in d])
    for hn, dirs in hinge_dirs.items():
        K = [[sum(u[i]*u[j] for u in dirs) for j in range(3)] for i in range(3)]
        # Characteristic polynomial / trace check via numpy if available
        try:
            import numpy as _np
            mineig = float(_np.linalg.eigvalsh(_np.array(K))[0])
            if mineig < 0.25:
                bad(f'{pn}: hinge node {hn} has weak 3D triangulation (min_eig={mineig:.3f} < 0.25, causes wobble/sag)')
        except ImportError:
            pass
print('bbox of all nodes: X %.3f Y %.3f Z %.3f' % tuple(max(c)-min(c) for c in zip(*N.values())))
print('nodes', len(N), 'beams+hydros', len(SK), '| warnings', warns)
print('RESULT', 'PASS (static only)' if ok else 'FAIL')
sys.exit(0 if ok else 1)
