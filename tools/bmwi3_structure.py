"""Body structure of the BMW i3: node table, skin faces and structural members.

Geometry is fitted to the visual mesh (build/art/body.dae section profiles), so the collision
envelope and the flexbody anchors sit on the visible surface. Layout follows the real LifeDrive split:

  cell / sill   CFRP passenger cell on the aluminium battery frame: stiff, yields late
  side, green   cell side frames and greenhouse (pillars, roof)
  frame         aluminium Drive-module rails, towers and cross-members: progressive crush
  crush         bumper beams and crash boxes: first load path
  skin          thermoplastic outer panels: light, soft, carry no structural load

All values ESTIMATE; tuned offline with physics_sim.py against the vanilla SBR4 body, not in game.
Coordinates: +X left, +Y back, +Z up. Left nodes end in "l"/"ll" and are mirrored to "r"/"rr";
names without a side suffix lie on the centre line.
"""
import math
import re

import numpy as np

# zone -> beamSpring [N/m], beamDamp [Ns/m], beamDeform [N], node weight before mass balancing [kg]
ZONES = {
    'skin':  dict(spring=0.7e6, damp=110, deform=4500,  weight=2.5),
    'crush': dict(spring=2.0e6, damp=180, deform=10500, weight=3.0),
    'side':  dict(spring=2.05e6, damp=150, deform=22000, weight=3.5),
    'sill':  dict(spring=3.0e6, damp=160, deform=30000, weight=10.0),
    'green': dict(spring=1.35e6, damp=130, deform=26000, weight=3.2),
    'frame': dict(spring=2.55e6, damp=180, deform=16500, weight=7.0),
    'cell':  dict(spring=4.0e6, damp=160, deform=90000, weight=10.0),
}
ZONE_ORDER = list(ZONES)            # weakest first: a beam takes the weaker zone of its two nodes
# beam class -> (beamDeform factor, beamSpring factor)
BEAM_CLASSES = {'main': (1.0, 1.0), 'cross': (0.6, 0.7), 'brace': (0.35, 0.5)}
PLASTIC_ZONES = {'skin'}            # nodeMaterial |NM_PLASTIC, everything else |NM_METAL
CABIN_Y = [-0.85, -0.42, 0.02, 0.46, 0.90]


def _left_nodes():
    """(name, x, y, z, zone) for the centre line and the left half."""
    rows = []
    for i, y in enumerate(CABIN_Y, 1):
        rows += [
            (f'f{i}',   0.000, y, 0.32, 'cell'),     # battery-frame floor
            (f'f{i}l',  0.420, y, 0.32, 'cell'),
            (f'f{i}ll', 0.800, y, 0.35, 'sill'),     # sill bottom
            (f't{i}',   0.000, y, 0.53, 'cell'),     # floor top / seat cross-member
            (f's{i}l',  0.845, y, 0.53, 'sill'),     # sill top
            (f'd{i}l',  0.862, y, 0.90, 'side'),     # waist line, widest point
            (f'b{i}l',  0.805, y, 1.14, 'side'),     # belt line
        ]
    rows += [
        # cowl and A-pillar base
        ('c0',   0.000, -1.22, 1.250, 'cell'), ('c0l', 0.420, -1.20, 1.235, 'cell'), ('c0ll', 0.760, -1.12, 1.190, 'cell'),
        # greenhouse: windshield mid, roof bows, spoiler edge
        ('r1', 0.000, -0.85, 1.470, 'green'), ('r1l', 0.700, -0.82, 1.400, 'green'),
        ('r2', 0.000, -0.40, 1.660, 'green'), ('r2l', 0.630, -0.40, 1.630, 'green'),
        ('r3', 0.000,  0.02, 1.703, 'green'), ('r3l', 0.635,  0.02, 1.655, 'green'),
        ('r4', 0.000,  0.46, 1.700, 'green'), ('r4l', 0.625,  0.46, 1.650, 'green'),
        ('r5', 0.000,  0.90, 1.676, 'green'), ('r5l', 0.600,  0.90, 1.635, 'green'),
        ('r6', 0.000,  1.30, 1.634, 'green'), ('r6l', 0.565,  1.30, 1.600, 'green'),
        ('r7', 0.000,  1.62, 1.585, 'green'), ('r7l', 0.420,  1.61, 1.550, 'green'),
        ('dp1l', 0.600, 1.66, 1.360, 'green'),
        # firewall and rear bulkhead
        ('dw1', 0.000, -1.00, 0.70, 'cell'), ('dw1l', 0.420, -1.00, 0.70, 'cell'),
        ('bh1', 0.000,  1.00, 0.72, 'cell'), ('bh1l', 0.450,  1.00, 0.72, 'cell'),
        # front Drive module: lower rails, upper rails, strut towers
        ('fx1', 0.000, -1.70, 0.37, 'frame'), ('fx1l', 0.420, -1.70, 0.37, 'frame'),
        ('fx2', 0.000, -1.10, 0.34, 'frame'), ('fx2l', 0.420, -1.10, 0.34, 'frame'),
        ('fu1l', 0.420, -1.70, 0.61, 'frame'), ('fu2l', 0.420, -1.40, 0.64, 'frame'),
        ('ft1l', 0.580, -1.50, 0.97, 'frame'), ('ft2l', 0.580, -1.08, 1.00, 'frame'),
        # front bumper beam
        ('fc1', 0.000, -1.90, 0.58, 'crush'), ('fc1l', 0.420, -1.88, 0.58, 'crush'), ('fc1ll', 0.660, -1.79, 0.58, 'crush'),
        # front bumper cover: lip, face, nose
        ('fb1', 0.000, -1.970, 0.36, 'skin'), ('fb1l', 0.420, -1.940, 0.36, 'skin'), ('fb1ll', 0.740, -1.80, 0.37, 'skin'),
        ('fb2', 0.000, -2.000, 0.62, 'skin'), ('fb2l', 0.420, -1.975, 0.62, 'skin'), ('fb2ll', 0.760, -1.83, 0.62, 'skin'),
        ('fb3', 0.000, -1.920, 0.96, 'skin'), ('fb3l', 0.420, -1.890, 0.83, 'skin'), ('fb3ll', 0.720, -1.78, 0.82, 'skin'),
        # hood and front fenders
        ('h1', 0.000, -1.60, 1.135, 'skin'), ('h1l', 0.420, -1.60, 1.110, 'skin'), ('h1ll', 0.760, -1.60, 0.990, 'skin'),
        ('h2', 0.000, -1.40, 1.183, 'skin'), ('h2l', 0.420, -1.40, 1.165, 'skin'), ('h2ll', 0.800, -1.285, 1.050, 'skin'),
        ('fe1l', 0.845, -1.700, 0.66, 'skin'), ('fe2l', 0.860, -1.285, 0.90, 'skin'),
        # rear Drive module: motor subframe, upper rails, lower cross-member, towers
        ('rs1l', 0.450, 1.10, 0.30, 'frame'), ('rs2l', 0.450, 1.55, 0.30, 'frame'),
        ('ru1l', 0.450, 1.40, 0.66, 'frame'), ('ru2l', 0.450, 1.72, 0.62, 'frame'),
        ('rx1', 0.000, 1.74, 0.38, 'frame'), ('rx1l', 0.450, 1.74, 0.38, 'frame'),
        ('rt1l', 0.580, 1.08, 1.00, 'frame'), ('rt2l', 0.580, 1.50, 0.97, 'frame'),
        # rear bumper beam
        ('rc1', 0.000, 1.90, 0.60, 'crush'), ('rc1l', 0.450, 1.88, 0.60, 'crush'), ('rc1ll', 0.620, 1.77, 0.60, 'crush'),
        # rear bumper cover: lip, face, tailgate sill
        ('rb1', 0.000, 1.930, 0.42, 'skin'), ('rb1l', 0.450, 1.900, 0.42, 'skin'), ('rb1ll', 0.740, 1.76, 0.42, 'skin'),
        ('rb2', 0.000, 2.000, 0.60, 'skin'), ('rb2l', 0.360, 1.985, 0.60, 'skin'), ('rb2ll', 0.720, 1.84, 0.62, 'skin'),
        ('rb3', 0.000, 1.960, 0.86, 'skin'), ('rb3l', 0.450, 1.930, 0.86, 'skin'), ('rb3ll', 0.700, 1.83, 0.86, 'skin'),
        # tailgate and rear quarters
        ('g1', 0.000, 1.93, 1.12, 'skin'), ('g1l', 0.500, 1.90, 1.10, 'skin'),
        ('g2', 0.000, 1.80, 1.34, 'skin'), ('g2l', 0.550, 1.78, 1.30, 'skin'),
        ('q1l', 0.866, 1.285, 0.90, 'side'), ('q2l', 0.820, 1.70, 0.68, 'side'),
        ('b6l', 0.790, 1.30, 1.14, 'side'), ('b7l', 0.700, 1.80, 1.14, 'side'),
    ]
    return rows


def _faces():
    """Outer shell of the left half as quads/triangles (node loops). Edges and crossings become beams,
    every face becomes collision triangles."""
    faces = [
        # front bumper cover
        ('fb1', 'fb1l', 'fb2l', 'fb2'), ('fb1l', 'fb1ll', 'fb2ll', 'fb2l'),
        ('fb2', 'fb2l', 'fb3l', 'fb3'), ('fb2l', 'fb2ll', 'fb3ll', 'fb3l'),
        # hood, cowl, windshield
        ('fb3', 'fb3l', 'h1l', 'h1'), ('fb3l', 'fb3ll', 'h1ll', 'h1l'),
        ('h1', 'h1l', 'h2l', 'h2'), ('h1l', 'h1ll', 'h2ll', 'h2l'),
        ('h2', 'h2l', 'c0l', 'c0'), ('h2l', 'h2ll', 'c0ll', 'c0l'),
        ('c0', 'c0l', 'r1l', 'r1'), ('c0l', 'c0ll', 'r1l'), ('r1', 'r1l', 'r2l', 'r2'),
        # front corner and fender (wheel arch stays open)
        ('fb1ll', 'fb2ll', 'fe1l'), ('fb2ll', 'fb3ll', 'h1ll', 'fe1l'),
        ('fe1l', 'h1ll', 'h2ll', 'fe2l'), ('fe2l', 'h2ll', 'c0ll', 'd1l'), ('d1l', 'c0ll', 'b1l'),
        # greenhouse side
        ('b1l', 'c0ll', 'r1l'), ('b1l', 'r1l', 'r2l', 'b2l'),
        # rear quarter
        ('d5l', 'b5l', 'b6l', 'q1l'), ('b5l', 'r5l', 'r6l', 'b6l'), ('q1l', 'b6l', 'b7l', 'q2l'),
        ('b6l', 'r6l', 'dp1l'), ('b6l', 'dp1l', 'b7l'), ('r6l', 'r7l', 'dp1l'),
        ('q2l', 'b7l', 'rb3ll', 'rb2ll'), ('q2l', 'rb2ll', 'rb1ll'),
        # tailgate
        ('r7', 'r7l', 'g2l', 'g2'), ('r7l', 'dp1l', 'g2l'), ('g2', 'g2l', 'g1l', 'g1'),
        ('g2l', 'dp1l', 'b7l', 'g1l'), ('g1', 'g1l', 'rb3l', 'rb3'), ('g1l', 'b7l', 'rb3ll', 'rb3l'),
        # rear bumper cover
        ('rb1', 'rb1l', 'rb2l', 'rb2'), ('rb1l', 'rb1ll', 'rb2ll', 'rb2l'),
        ('rb2', 'rb2l', 'rb3l', 'rb3'), ('rb2l', 'rb2ll', 'rb3ll', 'rb3l'),
    ]
    for i in range(1, 5):
        j = i + 1
        faces += [
            (f'f{i}', f'f{i}l', f'f{j}l', f'f{j}'), (f'f{i}l', f'f{i}ll', f'f{j}ll', f'f{j}l'),      # floor
            (f'f{i}ll', f's{i}l', f's{j}l', f'f{j}ll'), (f's{i}l', f'd{i}l', f'd{j}l', f's{j}l'),    # sill, door
            (f'd{i}l', f'b{i}l', f'b{j}l', f'd{j}l'),
        ]
    for i in range(2, 7):
        faces.append((f'r{i}', f'r{i}l', f'r{i + 1}l', f'r{i + 1}'))                                   # roof
    for i in range(2, 5):
        faces.append((f'b{i}l', f'r{i}l', f'r{i + 1}l', f'b{i + 1}l'))                                 # side glass
    return faces


def _members():
    """Structural members that are not shell edges: (class, [(a, b), ...]) for the left half."""
    main, brace = [], []
    for i in range(1, 6):
        main += [(f't{i}', f'f{i}'), (f't{i}', f'f{i}l'), (f't{i}', f's{i}l'), (f's{i}l', f'f{i}l'), (f'd{i}l', f'f{i}l')]
        brace += [(f'd{i}l', f't{i}'), (f'b{i}l', f't{i}'), (f'b{i}l', f'b{i}r'), (f'r{i}l', f'r{i}r'), (f'b{i}l', f'r{i}')]
        if i < 5:
            j = i + 1
            main += [(f't{i}', f't{j}'), (f't{i}', f'f{j}'), (f'f{i}', f't{j}'), (f't{i}', f's{j}l'), (f's{i}l', f't{j}'),
                     (f's{i}l', f'f{j}l'), (f'f{i}l', f's{j}l')]
    main += [
        # firewall, hinge pillar, dash cross-member
        ('dw1', 'dw1l'), ('dw1', 'f1'), ('dw1', 't1'), ('dw1', 'f1l'), ('dw1l', 'f1l'), ('dw1l', 'f1'), ('dw1l', 't1'),
        ('dw1l', 'f1ll'), ('dw1l', 's1l'), ('dw1l', 'd1l'), ('dw1l', 'c0ll'), ('dw1l', 'c0l'), ('dw1', 'c0'), ('dw1', 'c0l'),
        ('dw1l', 'c0'), ('dw1l', 'b1l'), ('c0ll', 's1l'), ('c0l', 't1'),
        # front lower rails and cross-members
        ('fx1', 'fx1l'), ('fx2', 'fx2l'), ('fx1', 'fx2'), ('fx1l', 'fx2l'), ('fx1', 'fx2l'), ('fx1l', 'fx2'),
        ('fx2', 'f1'), ('fx2l', 'f1l'), ('fx2', 'f1l'), ('fx2l', 'f1'), ('fx2l', 'f1ll'), ('fx2l', 'dw1l'), ('fx2', 'dw1'),
        ('fx2l', 'dw1'), ('fx2', 'dw1l'),
        # front upper rails
        ('fu1l', 'fu2l'), ('fu2l', 'dw1l'), ('fu1l', 'fx1l'), ('fu1l', 'fx2l'), ('fx1l', 'fu2l'), ('fu2l', 'fx2l'),
        ('fu1l', 'fu1r'), ('fu2l', 'fu2r'), ('fu1l', 'fx1'), ('fu2l', 'fx2'), ('fu2l', 'dw1'),
        # front towers
        ('ft1l', 'ft2l'), ('ft1l', 'fu1l'), ('ft1l', 'fu2l'), ('ft2l', 'fu2l'), ('ft2l', 'dw1l'), ('ft2l', 'c0ll'),
        ('ft2l', 'c0l'), ('ft1l', 'fx1l'),
        # front bumper beam and crash boxes
        ('fc1', 'fc1l'), ('fc1l', 'fc1ll'), ('fc1l', 'fu1l'), ('fc1l', 'fx1l'), ('fc1ll', 'fu1l'), ('fc1ll', 'fx1l'),
        ('fc1', 'fu1l'), ('fc1', 'fx1'), ('fc1l', 'fx1'), ('fc1ll', 'ft1l'),
        # front skin supports
        ('fb2', 'fc1'), ('fb2l', 'fc1l'), ('fb2ll', 'fc1ll'), ('fb2', 'fc1l'), ('fb2l', 'fc1'), ('fb2l', 'fc1ll'),
        ('fb2ll', 'fc1l'), ('fb1', 'fc1'), ('fb1l', 'fc1l'), ('fb1ll', 'fc1ll'), ('fb1', 'fx1'), ('fb1l', 'fx1l'),
        ('fb1ll', 'fx1l'), ('fb1l', 'fx1'), ('fb1', 'fx1l'), ('fb3', 'fc1'), ('fb3l', 'fc1l'), ('fb3ll', 'fc1ll'),
        ('fb3l', 'fu1l'), ('fb3ll', 'ft1l'), ('fb3l', 'ft1l'), ('fb3', 'fc1l'), ('fb3', 'fu1l'),
        ('h1l', 'ft1l'), ('h1ll', 'ft1l'), ('h1', 'ft1l'), ('h1l', 'fu1l'), ('h1l', 'fu2l'), ('h1', 'fu1l'),
        ('h2l', 'ft2l'), ('h2ll', 'ft2l'), ('h2', 'ft2l'), ('h2l', 'fu2l'), ('h2ll', 'ft1l'), ('h2', 'dw1'), ('h2l', 'ft1l'),
        ('fe1l', 'fc1ll'), ('fe1l', 'ft1l'), ('fe1l', 'fu1l'), ('fe1l', 'fx1l'), ('fe2l', 'ft1l'), ('fe2l', 'ft2l'),
        # rear bulkhead
        ('bh1', 'bh1l'), ('bh1', 'f5'), ('bh1', 't5'), ('bh1', 'f5l'), ('bh1l', 'f5l'), ('bh1l', 'f5'), ('bh1l', 't5'),
        ('bh1l', 'f5ll'), ('bh1l', 's5l'), ('bh1l', 'd5l'), ('bh1l', 'b5l'),
        # rear motor subframe
        ('rs1l', 'rs1r'), ('rs2l', 'rs2r'), ('rs1l', 'rs2l'), ('rs1l', 'rs2r'), ('rs1l', 'f5l'), ('rs1l', 'f5'),
        ('rs1l', 'f5ll'), ('rs1l', 'bh1l'), ('rs1l', 'bh1'), ('rs1l', 'ru1l'), ('rs2l', 'ru1l'), ('rs2l', 'ru2l'),
        ('rs2l', 'rx1l'), ('rs2l', 'rx1'), ('rs2l', 'bh1l'),
        # rear rails and cross-member
        ('bh1l', 'ru1l'), ('ru1l', 'ru2l'), ('ru2l', 'rx1l'), ('ru1l', 'rx1l'), ('rx1', 'rx1l'), ('ru2l', 'rx1'),
        ('ru1l', 'ru1r'), ('ru2l', 'ru2r'), ('bh1', 'ru1l'), ('ru1l', 'rx1'),
        # rear towers
        ('rt1l', 'rt2l'), ('rt1l', 'bh1l'), ('rt1l', 'ru1l'), ('rt2l', 'ru1l'), ('rt2l', 'ru2l'), ('rt1l', 'b5l'),
        ('rt1l', 'd5l'), ('rt1l', 'b6l'), ('rt2l', 'b6l'), ('rt2l', 'b7l'), ('rt1l', 'q1l'), ('rt2l', 'q1l'), ('rt2l', 'q2l'),
        # rear bumper beam and crash boxes
        ('rc1', 'rc1l'), ('rc1l', 'rc1ll'), ('rc1l', 'ru2l'), ('rc1l', 'rx1l'), ('rc1ll', 'ru2l'), ('rc1ll', 'rx1l'),
        ('rc1', 'ru2l'), ('rc1', 'rx1'), ('rc1l', 'rx1'), ('rc1ll', 'rt2l'),
        # rear skin supports
        ('rb2', 'rc1'), ('rb2l', 'rc1l'), ('rb2ll', 'rc1ll'), ('rb2', 'rc1l'), ('rb2l', 'rc1'), ('rb2l', 'rc1ll'),
        ('rb2ll', 'rc1l'), ('rb1', 'rc1'), ('rb1l', 'rc1l'), ('rb1ll', 'rc1ll'), ('rb1', 'rx1'), ('rb1l', 'rx1l'),
        ('rb1ll', 'rx1l'), ('rb1l', 'rx1'), ('rb1', 'rx1l'), ('rb3', 'rc1'), ('rb3l', 'rc1l'), ('rb3ll', 'rc1ll'),
        ('rb3l', 'ru2l'), ('rb3ll', 'rt2l'), ('rb3', 'rc1l'), ('rb3l', 'rt2l'),
        ('g1l', 'rt2l'), ('g1', 'rt2l'), ('g1', 'rc1'), ('g2l', 'rt2l'), ('g2', 'rt2l'),
        ('q2l', 'rc1ll'), ('q2l', 'ru2l'), ('q2l', 'rx1l'),
    ]
    brace += [
        ('c0', 't1'), ('c0ll', 't1'), ('c0l', 'r1'), ('c0ll', 'c0rr'),
        ('fu1l', 'fu2r'), ('ft1l', 'ft1r'), ('ft2l', 'ft2r'), ('ft1l', 'fx1'), ('ft2l', 'dw1'),
        ('ru1l', 'ru2r'), ('rt1l', 'rt1r'), ('rt2l', 'rt2r'), ('rt1l', 'bh1'), ('rt2l', 'rx1'),
        ('r5l', 'rt1l'), ('r6l', 'rt1l'), ('r6l', 'rt2l'), ('r7l', 'rt2l'), ('dp1l', 'rt2l'),
        ('r6l', 'r6r'), ('r7l', 'r7r'), ('b6l', 'b6r'), ('b7l', 'b7r'), ('b6l', 'r6'), ('g2', 'r6'),
    ]
    return [('main', main), ('brace', brace)]


def mirror(name):
    """Name of the opposite-side node ("f1ll" <-> "f1rr"); centre-line names map to themselves."""
    match = re.fullmatch(r'(.*\d)(l+|r+)', name)
    if not match:
        return name
    base, side = match.groups()
    return base + side.translate(str.maketrans('lr', 'rl'))


def _build():
    nodes, zones = {}, {}
    for name, x, y, z, zone in _left_nodes():
        nodes[name], zones[name] = (x, y, z), zone
        if mirror(name) != name:
            nodes[mirror(name)], zones[mirror(name)] = (-x, y, z), zone
    beams, triangles, skin = {}, [], set()

    def add_beam(a, b, cls):
        key = tuple(sorted((a, b)))
        if a not in nodes or b not in nodes:
            raise KeyError(f'beam {a}-{b}: unknown node')
        if a == b:
            raise ValueError(f'beam {a}-{a} has zero length')
        rank = list(BEAM_CLASSES).index
        if key not in beams or rank(cls) < rank(beams[key]):
            beams[key] = cls

    def add_face(loop):
        skin.update(loop)
        for k, a in enumerate(loop):
            add_beam(a, loop[(k + 1) % len(loop)], 'main')
        if len(loop) == 4:
            add_beam(loop[0], loop[2], 'cross')
            add_beam(loop[1], loop[3], 'cross')
            triangles.extend([(loop[0], loop[1], loop[2]), (loop[0], loop[2], loop[3])])
        else:
            triangles.append(tuple(loop))

    for loop in _faces():
        add_face(loop)
        mirrored = tuple(mirror(n) for n in loop)
        if set(mirrored) != set(loop):
            add_face(mirrored)
    for cls, pairs in _members():
        for a, b in pairs:
            add_beam(a, b, cls)
            add_beam(mirror(a), mirror(b), cls)
    return nodes, zones, beams, [_outward(t, nodes) for t in triangles], skin


def _outward(triangle, nodes):
    """Wind the triangle counter-clockwise seen from outside the body."""
    a, b, c = (np.array(nodes[n]) for n in triangle)
    centre = (a + b + c) / 3
    inside = np.array([0.0, min(max(centre[1], -1.2), 1.2), 0.9])
    normal = np.cross(b - a, c - a)
    return triangle if normal @ (centre - inside) > 0 else (triangle[0], triangle[2], triangle[1])


NODES, NODE_ZONES, BEAMS, TRIANGLES, SKIN_NODES = _build()


def zone_nodes(*zones):
    """{name: position} of all body nodes in the given zones."""
    return {name: NODES[name] for name, zone in NODE_ZONES.items() if zone in zones}


# nodes stiff enough to carry suspension and drivetrain mounts
HARDPOINTS = zone_nodes('cell', 'sill', 'frame')


def beam_properties(a, b, cls):
    """beamSpring, beamDamp, beamDeform of a body beam: weaker zone of its two nodes, scaled by beam class."""
    zone = ZONES[min(NODE_ZONES[a], NODE_ZONES[b], key=ZONE_ORDER.index)]
    deform_factor, spring_factor = BEAM_CLASSES[cls]
    return zone['spring'] * spring_factor, zone['damp'], zone['deform'] * deform_factor


def anchors(point, count=5, pool=None, min_distance=0.08, min_spread=0.35):
    """Names of the nearest hardpoints that hold `point` in all three directions.

    Takes the `count` nearest pool nodes at least `min_distance` away, then keeps adding the next
    nearest until the unit direction vectors span space (smallest singular value >= min_spread),
    so a mount is never held by a flat or in-line set of beams."""
    pool = pool or HARDPOINTS
    point = np.array(point, float)
    ranked = sorted((n for n in pool if math.dist(pool[n], point) >= min_distance),
                    key=lambda n: math.dist(pool[n], point))
    chosen = ranked[:count]
    for extra in ranked[count:]:
        directions = np.array([(np.array(pool[n]) - point) / math.dist(pool[n], point) for n in chosen])
        if np.linalg.svd(directions, compute_uv=False)[-1] >= min_spread:
            break
        chosen.append(extra)
    return chosen


def trigger_base_translation(pts, r, x, y, target_pt, size_xyz):
    """Local baseTranslation placing a triggers2 box centered on target_pt (BeamNG vz = vy x vx)."""
    o = np.array(pts[r], float)
    vx = np.array(pts[x], float) - o
    vx /= np.linalg.norm(vx)
    vy = np.array(pts[y], float) - o
    vy -= np.dot(vy, vx) * vx
    vy /= np.linalg.norm(vy)
    vz = np.cross(vy, vx)
    d = np.array(target_pt, float) - o
    return (
        float(np.dot(d, vx) - size_xyz[0] / 2),
        float(np.dot(d, vy) - size_xyz[1] / 2),
        float(np.dot(d, vz) - size_xyz[2] / 2),
    )
