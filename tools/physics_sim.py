#!/usr/bin/env python3
"""Offline explicit-integrator simulation of the generated node/beam network (NOT BeamNG).

Scenarios:
  drop   settle on the ground from the design pose; prints CG height and wheel loads
  crash  drive into a rigid wall; prints crush, deceleration, rebound and plastic energy

Usage:
  physics_sim.py drop  [--pc cfg.pc] [--time 3] a.jbeam b.jbeam ...
  physics_sim.py crash [--pc cfg.pc] [--speed 50] [--side front|rear|left] [--overlap 1.0]
                       [--max-restitution R] [--max-cell-strain S] a.jbeam b.jbeam ...
  --overlap < 1 narrows the obstacle: front/rear = offset barrier on the left, left = pole at mid-wheelbase.

Model (assumptions, not verified against the game source):
  * 2000 Hz symplectic Euler, nodes = point masses, beams = spring + damper along the beam.
  * NORMAL beams are elastic-perfectly-plastic: once the spring force exceeds beamDeform the rest length
    follows the beam, so the force stays at beamDeform. Compression hardens by old/new rest length.
    Stretching stops yielding at deformLimitExpansion. Beams break above beamStrength.
  * A beam cannot yield below MIN_LENGTH_RATIO of its original length. Stands in for the node/triangle
    self-collision the game has and this model does not.
  * SUPPORT beams only push. BOUNDED beams add beamLimitSpring/Damp outside their bound range.
  * Wall and ground contacts are inelastic with Coulomb friction; only "collision":true nodes touch the wall.
  * Each tire is one radial spring at the wheel centre (ground and wall), plus a stiff rim stop;
    sideways the wheel is a rim-stiff disc of tire width.
  * torsionbars, slidenodes and pressureWheel internals are not modelled.
"""
import argparse
import math
import sys

import numpy as np

from jbeam_common import iter_rows, load_vehicle, number

DT = 1 / 2000
GRAVITY = 9.81
TIRE_SPRING, TIRE_DAMP = 220000.0, 1200.0       # N/m, Ns/m per tire (ESTIMATE for 155/70R19 at 2.4 bar)
RIM_SPRING = 5.0e6                              # N/m once the tire is flattened onto the rim
TIRE_GROUND_FRICTION = 1.0
WALL_FRICTION = 0.6
MIN_LENGTH_RATIO = 0.2
DECEL_FILTER_S = 0.010                          # moving-average window for the reported deceleration
NORMAL, SUPPORT, BOUNDED = 0, 1, 2
AXIS = {'front': (1, -1.0), 'rear': (1, 1.0), 'left': (0, 1.0)}   # side -> (axis index, travel direction)


class Network:
    """Arrays describing the vehicle; built once from the JBeam data."""

    def __init__(self, vehicle):
        nodes = vehicle['nodes']
        self.names = list(nodes)
        index = {name: i for i, name in enumerate(self.names)}
        self.index = index
        self.x0 = np.array([nodes[n][0] for n in self.names], float)
        self.mass = np.array([number(nodes[n][1].get('nodeWeight'), 0.0) for n in self.names])
        self.collides = np.array([bool(nodes[n][1].get('collision', True)) for n in self.names])
        self.friction = np.array([number(nodes[n][1].get('frictionCoef'), 1.0) for n in self.names])
        self.groups = [nodes[n][1].get('group', '') for n in self.names]

        self.wheels = []
        for row, options in vehicle['wheels']:
            n_outer, n_inner = index[row[3]], index[row[4]]
            wheel_mass = number(options.get('hubWeight'), 0.0) + number(options.get('tireWeight'), 0.0)
            self.mass[[n_outer, n_inner]] += wheel_mass / 2
            self.wheels.append(dict(name=row[0], nodes=(n_outer, n_inner),
                                    radius=number(options.get('radius'), 0.35),
                                    rim_radius=number(options.get('hubRadius'), 0.24),
                                    half_width=max(number(options.get('tireWidth'), 0.2),
                                                   number(options.get('hubWidth'), 0.2)) / 2))

        rows = []
        for a, b, o in vehicle['beams']:
            beam_type = str(o.get('beamType', '|NORMAL'))
            kind = SUPPORT if 'SUPPORT' in beam_type else BOUNDED if 'BOUNDED' in beam_type else NORMAL
            length = math.dist(nodes[a][0], nodes[b][0])
            damp = number(o.get('beamDamp'), 580.0)
            rebound = number(o.get('beamDampRebound'), damp)
            pr_raw = o.get('precompressionRange')
            rest = (length + float(pr_raw)) if isinstance(pr_raw, (int, float)) else length * number(o.get('beamPrecompression'), 1.0)
            short = number(o.get('shortBoundRange'), number(o.get('beamShortBound'), 1.0) * rest)
            long_ = number(o.get('longBoundRange'), number(o.get('beamLongBound'), 1.0) * rest)
            rows.append((index[a], index[b], kind, length,
                         number(o.get('beamSpring'), 4300000.0), damp, rest,
                         number(o.get('beamDeform'), 220000.0), number(o.get('beamStrength'), math.inf),
                         number(o.get('deformLimitExpansion'), math.inf),
                         rebound, number(o.get('beamDampFast'), damp), number(o.get('beamDampReboundFast'), rebound),
                         number(o.get('beamDampVelocitySplit'), math.inf),
                         rest - short, rest + long_,
                         number(o.get('beamLimitSpring'), 0.0), number(o.get('beamLimitDamp'), 0.0),
                         number(o.get('beamLimitDampRebound'), number(o.get('beamLimitDamp'), 0.0))))
        cols = list(zip(*rows))
        self.a, self.b, self.kind = (np.array(c, int) for c in cols[:3])
        (self.length0, self.spring, self.damp, self.rest0, self.deform0, self.strength, self.expansion,
         self.damp_rebound, self.damp_fast, self.damp_rebound_fast, self.velocity_split,
         self.bound_min, self.bound_max, self.limit_spring, self.limit_damp,
         self.limit_damp_rebound) = (np.array(c, float) for c in cols[3:])

    def centre_of_mass(self, x):
        return (x * self.mass[:, None]).sum(0) / self.mass.sum()


class Wall:
    """Rigid obstacle: the half-space beyond `position` along direction*axis, for the nodes in its path."""

    def __init__(self, net, side, overlap):
        self.axis, self.direction = AXIS[side]
        self.position = self.direction * ((net.x0[net.collides, self.axis] * self.direction).max() + 0.005)
        self.in_path = np.ones(len(net.names), bool)
        if overlap < 1.0:
            across = net.x0[:, 1 - self.axis]
            span = across[net.collides]
            if self.axis == 1:      # offset barrier: only the left `overlap` share of the width is hit
                self.in_path = across >= span.max() - overlap * np.ptp(span)
            else:                   # pole: only the middle `overlap` share of the length is hit
                self.in_path = np.abs(across - (span.max() + span.min()) / 2) <= overlap * np.ptp(span) / 2


class State:
    def __init__(self, net, velocity=(0.0, 0.0, 0.0)):
        self.x = net.x0.copy()
        self.v = np.tile(np.array(velocity, float), (len(net.x0), 1))
        self.rest = net.rest0.copy()
        self.deform = net.deform0.copy()
        self.alive = np.ones(len(net.a), bool)
        self.beam_plastic = np.zeros(len(net.a), float)
        self.plastic_work = 0.0


def beam_forces(net, s):
    """Per-node force from all beams; updates plastic rest lengths and broken beams in place."""
    delta = s.x[net.b] - s.x[net.a]
    length = np.linalg.norm(delta, axis=1)
    unit = delta / length[:, None]
    rate = np.einsum('ij,ij->i', s.v[net.b] - s.v[net.a], unit)

    yielding = (net.kind == NORMAL) & s.alive
    spring_force = net.spring * (length - s.rest)
    crush = yielding & (spring_force < -s.deform)
    stretch = yielding & (spring_force > s.deform)
    new_rest = s.rest.copy()
    new_rest[crush] = np.maximum(length[crush] + s.deform[crush] / net.spring[crush],
                                 np.minimum(s.rest[crush], MIN_LENGTH_RATIO * net.length0[crush]))
    new_rest[stretch] = np.minimum(length[stretch] - s.deform[stretch] / net.spring[stretch],
                                   np.maximum(s.rest[stretch], net.length0[stretch] * net.expansion[stretch]))
    yielded = crush | stretch
    if yielded.any():
        dw = s.deform[yielded] * np.abs(new_rest[yielded] - s.rest[yielded])
        s.beam_plastic[yielded] += dw
        s.plastic_work += float(np.sum(dw))
    s.deform[crush] *= s.rest[crush] / new_rest[crush]
    s.rest = new_rest
    spring_force = net.spring * (length - s.rest)

    extending = rate > 0
    slow = np.where(extending, net.damp_rebound, net.damp)
    fast = np.where(extending, net.damp_rebound_fast, net.damp_fast)
    speed = np.abs(rate)
    damp_force = np.sign(rate) * (slow * np.minimum(speed, net.velocity_split)
                                  + fast * np.maximum(speed - net.velocity_split, 0.0))
    force = spring_force + damp_force
    sup = net.kind == SUPPORT
    force[sup & (length > s.rest)] = 0.0
    force[sup] = np.minimum(force[sup], 0.0)

    bounded = net.kind == BOUNDED
    over = np.where(bounded, np.maximum(length - net.bound_max, 0.0), 0.0)
    under = np.where(bounded, np.maximum(net.bound_min - length, 0.0), 0.0)
    limited = (over > 0) | (under > 0)
    lim_rebound = ((over > 0) & (rate < 0)) | ((under > 0) & (rate > 0))
    lim_damp = np.where(lim_rebound, net.limit_damp_rebound, net.limit_damp)
    force += net.limit_spring * (over - under) + np.where(limited, lim_damp * rate, 0.0)

    s.alive &= np.abs(force) <= net.strength
    force[~s.alive] = 0.0

    pull = force[:, None] * unit
    out = np.zeros_like(s.x)
    for axis in range(3):
        out[:, axis] = (np.bincount(net.a, pull[:, axis], len(s.x)) - np.bincount(net.b, pull[:, axis], len(s.x)))
    return out


def tire_forces(net, s, ground_z, wall=None):
    """Radial tire springs against the ground (and the wall). Returns (node forces, vertical loads)."""
    out = np.zeros_like(s.x)
    loads = []
    for wheel in net.wheels:
        i, j = wheel['nodes']
        centre = (s.x[i] + s.x[j]) / 2
        velocity = (s.v[i] + s.v[j]) / 2
        squash = wheel['radius'] - (centre[2] - ground_z)
        load = max(0.0, TIRE_SPRING * squash - TIRE_DAMP * velocity[2]) if squash > 0 else 0.0
        loads.append(load)
        force = np.array([0.0, 0.0, load])
        if wall is not None and wall.in_path[i]:
            axis, direction, position = wall.axis, wall.direction, wall.position
            # seen from the side the wheel is a rim-stiff disc; from the front a tire with the rim behind it
            reach, tire_depth = (wheel['half_width'], 0.0) if axis == 0 else (wheel['radius'], wheel['radius'] - wheel['rim_radius'])
            depth = reach - (position - centre[axis]) * direction
            if depth > 0:
                push = TIRE_SPRING * min(depth, tire_depth) + RIM_SPRING * max(depth - tire_depth, 0.0)
                force[axis] -= direction * max(0.0, push + TIRE_DAMP * velocity[axis] * direction)
            if axis == 0 and load > 0:      # side impact: tires scrub sideways on the ground
                force[0] -= TIRE_GROUND_FRICTION * load * math.tanh(velocity[0] / 0.2)
        out[i] += force / 2
        out[j] += force / 2
    return out, loads


def plane_contact(net, s, axis, direction, position, mask):
    """Inelastic contact of the masked nodes with the half-space beyond `position` along +direction*axis."""
    depth = (s.x[:, axis] - position) * direction
    hit = mask & (depth > 0)
    if not hit.any():
        return
    s.x[hit, axis] = position
    normal_speed = np.maximum(s.v[hit, axis] * direction, 0.0)
    s.v[hit, axis] -= normal_speed * direction
    tangent = [k for k in range(3) if k != axis]
    slide = s.v[np.ix_(hit, tangent)]
    slide_speed = np.linalg.norm(slide, axis=1)
    keep = np.maximum(0.0, 1.0 - WALL_FRICTION * net.friction[hit] * normal_speed / np.maximum(slide_speed, 1e-9))
    s.v[np.ix_(hit, tangent)] = slide * keep[:, None]


def step(net, s, ground_z, wall=None):
    force = beam_forces(net, s)
    tire, loads = tire_forces(net, s, ground_z, wall)
    force += tire
    force[:, 2] -= net.mass * GRAVITY
    s.v += DT * force / net.mass[:, None]
    s.x += DT * s.v
    plane_contact(net, s, 2, -1.0, ground_z, net.collides)
    if wall is not None:
        plane_contact(net, s, wall.axis, wall.direction, wall.position, net.collides & wall.in_path)
    return loads


def ground_height(net):
    return min(net.x0[w['nodes'], 2].mean() - w['radius'] for w in net.wheels)


def _report_drop_diagnostics(net, s):
    spd = np.linalg.norm(s.v, axis=1)
    top_n = np.argsort(-spd)[:5]
    print('  top fastest nodes:', ', '.join(f'{net.names[i]}({spd[i]:.2f}m/s,{net.mass[i]:.2f}kg)' for i in top_n))
    if s.plastic_work > 0:
        top_b = np.argsort(-s.beam_plastic)[:5]
        parts = [f'{net.names[net.a[i]]}-{net.names[net.b[i]]}({s.beam_plastic[i]:.0f}J)' for i in top_b if s.beam_plastic[i] > 0]
        print('  top yielding beams:', ', '.join(parts))
    if not s.alive.all():
        broken = [f'{net.names[net.a[i]]}-{net.names[net.b[i]]}' for i in np.flatnonzero(~s.alive)[:10]]
        print('  broken beams:', ', '.join(broken))


def run_drop(net, duration):
    s = State(net)
    ground = ground_height(net)
    history = []
    for n in range(int(duration / DT)):
        loads = step(net, s, ground)
        if not np.isfinite(s.x).all():
            _report_drop_diagnostics(net, s)
            sys.exit(f'FAIL: simulation diverged at t={n * DT:.3f} s')
        if n % 100 == 0:
            history.append((n * DT, net.centre_of_mass(s.x)[2], *loads, float(np.abs(s.v).max())))
    history = np.array(history)
    print('t[s]  CGz[m]  wheel loads [N] ' + ' '.join(w['name'] for w in net.wheels) + '   max|v|')
    for row in history[::max(1, len(history) // 15)]:
        print('%.2f  %.4f  ' % tuple(row[:2]) + ' '.join('%6.0f' % f for f in row[2:-1]) + '   %.2f' % row[-1])
    late = history[history[:, 0] > duration * 0.6]
    total = net.mass.sum() * GRAVITY
    print('CGz final %.4f m, late CGz range %.4f m, late max|v| %.3f m/s, sum of wheel loads %.0f N (weight %.0f N)'
          % (history[-1, 1], np.ptp(late[:, 1]), late[:, -1].max(), late[-1, 2:-1].sum(), total))
    print('plastic work %.0f J (must be 0: nothing may yield at rest), broken beams %d' % (s.plastic_work, (~s.alive).sum()))
    settled = np.ptp(late[:, 1]) < 0.005 and s.plastic_work == 0 and s.alive.all()
    if not settled:
        _report_drop_diagnostics(net, s)
    print('RESULT', 'PASS' if settled else 'FAIL')
    return settled


def _slice_network(net, beam_mask):
    sub = object.__new__(Network)
    sub.names, sub.index, sub.x0, sub.mass = net.names, net.index, net.x0, net.mass
    sub.collides, sub.friction, sub.groups, sub.wheels = net.collides, net.friction, net.groups, []
    for attr in ('a', 'b', 'kind', 'length0', 'spring', 'damp', 'rest0', 'deform0', 'strength', 'expansion',
                 'damp_rebound', 'damp_fast', 'damp_rebound_fast', 'velocity_split',
                 'bound_min', 'bound_max', 'limit_spring', 'limit_damp', 'limit_damp_rebound'):
        setattr(sub, attr, getattr(net, attr)[beam_mask])
    return sub


def run_closures(net, vehicle, duration=3.0):
    """Static hinge/coupler check + 1-DOF opening/settling simulation for every advancedCouplerControl part."""
    all_ok = True
    found = 0
    for pn in vehicle['chain']:
        part = vehicle['parts'][pn]
        couplers = [c[1]['name'] for c in part.get('controller', [])[1:]
                    if isinstance(c, list) and c[0] == 'advancedCouplerControl' and len(c) > 1 and isinstance(c[1], dict)]
        if not couplers:
            continue
        found += 1
        c_nodes = {row[0] for row, _ in iter_rows(part, 'nodes', 4)}
        for srow in part.get('slots', [])[1:]:
            if isinstance(srow, list) and len(srow) > 1 and srow[1] in vehicle['parts']:
                c_nodes |= {row[0] for row, _ in iter_rows(vehicle['parts'][srow[1]], 'nodes', 4)}
        is_c = np.array([n in c_nodes for n in net.names], bool)
        # Hinge nodes: closure nodes joined to non-closure body nodes by a positive-spring |NORMAL beam
        hinges = set()
        for idx in range(len(net.a)):
            if net.kind[idx] == NORMAL and net.spring[idx] > 0:
                ai, bi = net.a[idx], net.b[idx]
                if is_c[ai] != is_c[bi]:
                    hinges.add(ai if is_c[ai] else bi)
        if len(hinges) != 2:
            print(f'FAIL {pn}: expected 2 hinge nodes, found {len(hinges)} ({[net.names[i] for i in sorted(hinges)]})')
            all_ok = False
            continue
        h0, h1 = sorted(hinges)
        p0, p1 = net.x0[h0], net.x0[h1]
        u = (p1 - p0) / np.linalg.norm(p1 - p0)

        cfg = part.get(couplers[0], {})
        hdr = cfg['couplerNodes'][0]
        row = cfg['couplerNodes'][1]
        c1 = net.index[row[hdr.index('cid1')]]
        c2 = net.index[row[hdr.index('cid2')]]
        catch_r = float(row[hdr.index('couplingStartRadius')])
        f1 = net.index[row[hdr.index('forceCid1')]]
        f2 = net.index[row[hdr.index('forceCid2')]]
        open_mag = float(cfg.get('openForceMagnitude', 0.0))
        open_dur = float(cfg.get('openForceDuration', 0.0))
        close_mag = float(cfg.get('closeForceMagnitude', 0.0))
        close_dur = float(cfg.get('closeForceDuration', 0.0))

        r0 = net.x0[f2] - p0
        r_perp0 = r0 - np.dot(r0, u) * u
        lever = float(np.linalg.norm(r_perp0))
        f_dir0 = (net.x0[f2] - net.x0[f1]) / np.linalg.norm(net.x0[f2] - net.x0[f1])
        torque_vec = np.cross(r_perp0, f_dir0)
        torque_sign = 1.0 if np.dot(torque_vec, u) >= 0 else -1.0
        torque_arm = abs(float(np.dot(torque_vec, u)))
        if lever < 0.15 or torque_arm < 0.10:
            print(f'FAIL {pn}: degenerate coupler open torque (lever={lever:.2f}m, arm={torque_arm:.2f}m)')
            all_ok = False
            continue

        # Phase 0: closed-state static preload check (coupler locked: c2 pinned to c1)
        sub = _slice_network(net, is_c[net.a] | is_c[net.b])
        is_c_free = is_c.copy()
        is_c_free[c2] = False
        s0 = State(sub)
        for _ in range(int(0.5 / DT)):
            force = beam_forces(sub, s0)
            force[is_c_free, 2] -= sub.mass[is_c_free] * GRAVITY
            s0.v[is_c_free] += DT * force[is_c_free] / sub.mass[is_c_free, None]
            s0.x[is_c_free] += DT * s0.v[is_c_free]
        rest_disp_mm = float(np.linalg.norm(s0.x[is_c] - sub.x0[is_c], axis=1).max() * 1000.0) if np.isfinite(s0.x[is_c]).all() else 9999.0

        # Phase 1: open and settle with body held rigid
        s = State(sub)
        u_open = u * torque_sign
        ref_perp = r_perp0 / lever
        ref_tang = np.cross(u_open, ref_perp)
        peak_deg = 0.0
        final_deg = 0.0
        late_angles = []
        diverged = False
        steps = int(duration / DT)
        open_steps = int(open_dur / DT)
        late_start = int(max(0.0, duration - 0.5) / DT)
        for k in range(steps):
            force = beam_forces(sub, s)
            if k < open_steps and open_mag > 0:
                dv = s.x[f2] - s.x[f1]
                force[f2] += open_mag * dv / max(float(np.linalg.norm(dv)), 1e-6)
            force[is_c, 2] -= sub.mass[is_c] * GRAVITY
            s.v[is_c] += DT * force[is_c] / sub.mass[is_c, None]
            s.x[is_c] += DT * s.v[is_c]
            if not np.isfinite(s.x[is_c]).all():
                diverged = True
                break
            if k % 20 == 0 or k == steps - 1:
                rn = s.x[f2] - p0
                rp = rn - np.dot(rn, u_open) * u_open
                ang = math.degrees(math.atan2(float(np.dot(rp, ref_tang)), float(np.dot(rp, ref_perp))))
                peak_deg = max(peak_deg, ang)
                final_deg = ang
                if k >= late_start:
                    late_angles.append(ang)
        late_ptp = float(np.ptp(late_angles)) if late_angles else 999.0

        # Phase 2: close from settled open state and verify latch reaches couplingStartRadius
        close_min_dist = float(np.linalg.norm(s.x[c2] - s.x[c1]))
        close_steps = int(max(close_dur + 0.6, 1.5) / DT)
        close_force_steps = int(close_dur / DT)
        if not diverged and close_mag > 0:
            for k in range(close_steps):
                force = beam_forces(sub, s)
                if k < close_force_steps:
                    dv = s.x[f1] - s.x[f2]
                    force[f2] += close_mag * dv / max(float(np.linalg.norm(dv)), 1e-6)
                force[is_c, 2] -= sub.mass[is_c] * GRAVITY
                s.v[is_c] += DT * force[is_c] / sub.mass[is_c, None]
                s.x[is_c] += DT * s.v[is_c]
                if not np.isfinite(s.x[is_c]).all():
                    diverged = True
                    break
                d_latch = float(np.linalg.norm(s.x[c2] - s.x[c1]))
                if d_latch < close_min_dist:
                    close_min_dist = d_latch
                if d_latch <= catch_r:
                    break

        rebound = peak_deg - final_deg
        broken = int((~s.alive).sum())
        latched = close_min_dist <= catch_r
        ok = ((not diverged) and broken == 0 and rest_disp_mm < 10.0
              and peak_deg >= 15.0 and final_deg >= 15.0 and late_ptp < 4.0 and latched)
        status = 'PASS' if ok else 'FAIL'
        print(f'{status} {pn:18s} hinges=({net.names[h0]},{net.names[h1]}) lever={lever:.2f}m | '
              f'rest={rest_disp_mm:4.1f}mm peak={peak_deg:5.1f}deg final={final_deg:5.1f}deg ptp={late_ptp:4.1f}deg '
              f'close_d={close_min_dist:.3f}m(<= {catch_r:.2f}m) broken={broken}')
        if not ok:
            all_ok = False
    print(f'closures checked: {found}')
    print('RESULT', 'PASS' if all_ok else 'FAIL')
    return all_ok


def run_crash(net, speed_kmh, side, overlap, duration):
    wall = Wall(net, side, overlap)
    axis, direction = wall.axis, wall.direction
    speed = speed_kmh / 3.6
    velocity = [0.0, 0.0, 0.0]
    velocity[axis] = direction * speed
    s = State(net, velocity)
    ground = ground_height(net)

    # occupant cell = nodes around the seats, far reference = the half of the car away from the wall
    along = net.x0[:, 1]
    is_closure = np.array([n.startswith(('df', 'dr', 'tg', 'hd', 'bf', 'fn', 'mi')) for n in net.names])
    cell = (np.abs(along) < 0.9) & net.collides & ~is_closure
    cell_front, cell_rear = np.flatnonzero(cell & (along < -0.3)), np.flatnonzero(cell & (along > 0.3))
    far = (net.x0[:, axis] * direction < 0) & (net.mass > 0)
    far_mass = net.mass[far]
    def far_position(): return float((s.x[far, axis] * far_mass).sum() / far_mass.sum())
    def far_velocity(): return float((s.v[far, axis] * far_mass).sum() / far_mass.sum())
    def cell_spans():       # every front-to-rear distance across the cell; insensitive to the car rotating
        return np.linalg.norm(s.x[cell_front][:, None] - s.x[cell_rear][None], axis=2)

    kinetic0 = 0.5 * net.mass.sum() * speed ** 2
    far0, cell0 = far_position(), cell_spans()
    travel, cell_strain, speeds, times = 0.0, 0.0, [], []
    for n in range(int(duration / DT)):
        step(net, s, ground, wall)
        if not np.isfinite(s.x).all():
            sys.exit(f'FAIL: simulation diverged at t={n * DT:.3f} s')
        travel = max(travel, (far_position() - far0) * direction)
        cell_strain = max(cell_strain, float((1 - cell_spans() / cell0).max()))
        speeds.append(far_velocity() * direction)
        times.append(n * DT)
    speeds = np.array(speeds)
    window = max(1, int(DECEL_FILTER_S / DT))
    smooth = np.convolve(speeds, np.ones(window) / window, mode='valid')
    decel = -np.diff(smooth) / DT / GRAVITY
    stop = int(np.argmax(speeds <= 0)) if (speeds <= 0).any() else len(speeds) - 1
    rebound = max(0.0, -speeds[stop:].min())
    centre_speed = float((s.v[:, axis] * net.mass).sum() / net.mass.sum()) * direction
    restitution = max(0.0, -centre_speed) / speed
    cell_set = float((1 - cell_spans() / cell0).max())
    yielded = int(np.sum(np.abs(s.rest - net.rest0) > 1e-4))

    print(f'{side} impact, {speed_kmh:.0f} km/h, overlap {overlap:.0%}: {len(net.names)} nodes, {len(net.a)} beams, '
          f'{net.mass.sum():.0f} kg, kinetic energy {kinetic0 / 1000:.1f} kJ')
    print('  t[ms]  speed[km/h]')
    for k in range(0, len(times), max(1, len(times) // 12)):
        print('  %5.0f  %7.1f' % (times[k] * 1000, speeds[k] * 3.6))
    print(f'  max dynamic crush        {travel:.3f} m   (stop after {times[stop] * 1000:.0f} ms)')
    print(f'  deceleration             peak {decel.max():.0f} g, mean to stop {speed / max(times[stop], DT) / GRAVITY:.0f} g '
          f'({DECEL_FILTER_S * 1000:.0f} ms average, far half of the car)')
    print(f'  rebound speed            {rebound * 3.6:.1f} km/h far half, whole-car restitution {restitution:.2f}')
    print(f'  plastic work             {s.plastic_work / 1000:.1f} kJ = {s.plastic_work / kinetic0:.0%} of the kinetic energy')
    print(f'  beams yielded / broken   {yielded} / {int((~s.alive).sum())} of {len(net.a)}')
    print(f'  occupant cell shortening worst span: peak {cell_strain:.1%}, permanent {cell_set:.1%}')
    return dict(restitution=restitution, cell_strain=cell_strain, crush=travel, peak_g=float(decel.max()))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('scenario', choices=('drop', 'crash', 'closures'))
    parser.add_argument('files', nargs='+')
    parser.add_argument('--pc')
    parser.add_argument('--time', type=float)
    parser.add_argument('--speed', type=float, default=50.0, help='impact speed [km/h]')
    parser.add_argument('--side', choices=sorted(AXIS), default='front')
    parser.add_argument('--overlap', type=float, default=1.0, help='share of the car facing the obstacle')
    parser.add_argument('--max-restitution', type=float, help='fail above this rebound/impact speed ratio')
    parser.add_argument('--max-cell-strain', type=float, help='fail above this peak occupant-cell shortening')
    args = parser.parse_args()
    vehicle = load_vehicle(args.files, args.pc, lambda m: sys.exit('chain error: ' + m))
    net = Network(vehicle)
    if args.scenario == 'drop':
        sys.exit(0 if run_drop(net, args.time or 3.0) else 1)
    if args.scenario == 'closures':
        sys.exit(0 if run_closures(net, vehicle, args.time or 3.0) else 1)
    result = run_crash(net, args.speed, args.side, args.overlap, args.time or 0.3)
    failed = [f'{key} {result[key]:.2f} > {limit}' for key, limit in
              (('restitution', args.max_restitution), ('cell_strain', args.max_cell_strain))
              if limit is not None and result[key] > limit]
    print('RESULT', 'FAIL: ' + ', '.join(failed) if failed else 'PASS')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
