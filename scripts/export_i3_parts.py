#!/usr/bin/env python3
"""Export ALL 20 BMW i3 parts from the FBX into BeamNG-ready DAE files.

Paths are resolved relative to the project root (parent of this scripts/
folder), so this works on any machine without changing source. Override with
the env vars BMWI3_FBX and BMWI3_ART if you keep the model elsewhere.

Project layout assumed:
  <root>/
    scripts/export_i3_parts.py    (this file)
    scripts/fbx_parse2.py
    assets/2014_BMW_i3_LOW.fbx    (the FBX model you downloaded)
    assets/textures/*.jpg         (the 8 texture JPGs that ship with the FBX)
    build/art/                    (this script writes body/doors/wheels/interior/steering .dae here)
    build/generated/             (this script writes parts_export_report.txt here)

Correctness notes (deep-analysis session):
  * FBX 7400, UnitScaleFactor 0.1 => 1 raw unit = 1 mm. Models use [uid, name, class].
  * Every Model has Lcl Translation T (mm, FBX Y-up world) + PreRotation (-90,0,0)
    (Max Z-up -> FBX Y-up). FBX world = T + Rx(-90)*raw.
  * jbeam frame: X=+left, Y=+rear(-front), Z=+up, meters:
        jx = (T.x + raw.x) * 0.001
        jy = (raw.y - T.z) * 0.001
        jz = (T.y + raw.z) * 0.001
  * LayerElementMaterial: ByPolygon -> index into the per-MODEL material list
    (connection order), NOT the global material list.
  * LayerElementNormal: ByPolygonVertex/Direct -> one normal per polygon corner.
  * LayerElementUV: ByPolygonVertex/IndexToDirect -> per-corner UVIndex.

Output DAEs (<root>/build/art/):
  body.dae      body, headlights, taillights, undercarriage   (flexbodies -> chassis)
  interior.dae  interior, dash, seats
  doors.dae     doorFL, doorFR, doorRL, doorRR
  wheels.dae    i3_wheel_{FL,FR,RL,RR} (rim+disc+logos)  -> bound to wheel_XX hub groups
                i3_tire_{FL,FR,RL,RR}  (tire tread)      -> bound to tire_XX groups
                caliper_{FL,FR,RL,RR}  (from the 4 separate Brake parts)
  steering.dae  i3_steer, centered at origin, +Z toward driver along the steering
                column, +X top, +Y left  (works with baseRotation {0,90,180},
                rotation axis {0,0,1}, baseTranslation {0,0,0} - the steer_01a pattern)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fbx_parse2 import FBXDoc

# Resolve project root as parent of this scripts/ folder.
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
ART = os.environ.get('BMSI3_ART', os.path.join(ROOT, 'build', 'art'))
GEN = os.environ.get('BMSI3_GEN', os.path.join(ROOT, 'build', 'generated'))

# FBX auto-discovery (first match wins):
#   1. BMSI3_FBX env var (absolute or relative to project root)
#   2. <root>/assets/2014_BMW_i3_LOW.fbx                              (flat copy)
#   3. <root>/assets/2014_BMW_i3/2014_BMW_i3_FBX/2014_BMW_i3_LOW.fbx  (whole-folder copy)
#   4. <root>/2014_BMW_i3/2014_BMW_i3_FBX/2014_BMW_i3_LOW.fbx          (no copy, in-place)
FBX_CANDIDATES = [
    os.path.join(ROOT, 'assets', '2014_BMW_i3_LOW.fbx'),
    os.path.join(ROOT, 'assets', '2014_BMW_i3', '2014_BMW_i3_FBX', '2014_BMW_i3_LOW.fbx'),
    os.path.join(ROOT, '2014_BMW_i3', '2014_BMW_i3_FBX', '2014_BMW_i3_LOW.fbx'),
]
FBX = os.environ.get('BMSI3_FBX')
if FBX:
    # Resolve relative paths against the project root, not the cwd
    # (export.sh may have cd'd into tools/).
    if not os.path.isabs(FBX):
        FBX = os.path.join(ROOT, FBX)
else:
    FBX = next((p for p in FBX_CANDIDATES if os.path.exists(p)), FBX_CANDIDATES[0])

# ---- interior node design (MUST match tools/gen_interior.py INT_NODES) ----
# Physics spawn pose calibration (flexbodies render at DAE pose + node motion,
# so meshes must be authored against the node SPAWN positions):
#   physics axle spawn Z = 0.4608 (hub nodes fw1l/fw1ll etc.), model wheel center
#   Z = 0.3594  ->  global Z shift +0.1014
#   physics axle Y: front -1.2850 (model -1.2797), rear +1.2850 (model +1.2708)
#   X is NOT shifted: model wheel outer face (0.86) is flush with the fender
#   (0.868); the physics hub ring (0.7855 center) stays 7 cm outboard of the
#   visual wheel - least-visible error, noted in the report.
DZ = 0.4608 - 0.35940                       # +0.1014 global Z shift
AXLE_DELTA = {                              # per-axle (dy, dz) for wheels + calipers
    'F': (-1.2850 - (-1.27971), DZ),        # front axle
    'R': (+1.2850 - (+1.27084), DZ),        # rear axle
}
INT_STRW = (0.329, -0.367, 1.055 + DZ)     # steering wheel hub center (model + DZ)
DSH_L = (0.329, -0.550, 0.980 + DZ)        # dash left anchor (down the column, 22.3 deg tilt)
DSH_C = (0.000, -0.550, 0.980 + DZ)
DSH_R = (-0.329, -0.550, 0.980 + DZ)

WHEEL_TIRE_MAT = 'WheelTireBump'
WHEEL_CALIPER_MAT = 'BrakeCaliper'   # excluded from rim mesh (separate caliper parts)


def obj_name(raw):
    s = raw.split('\x00\x01')[0]
    return s.split('::')[-1].strip() if '::' in s else s.strip()


def vsub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def vdot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def vnorm(a):
    l = math.sqrt(vdot(a, a))
    return (a[0] / l, a[1] / l, a[2] / l)


# ---------------------------------------------------------------------------
# FBX loading
# ---------------------------------------------------------------------------
class Part:
    def __init__(self, name, T, verts, faces, face_mats, corner_norms, corner_uvs, mats):
        self.name = name          # clean part name
        self.T = T                # FBX Lcl Translation (mm)
        self.verts = verts        # raw vertices (mm)
        self.faces = faces        # list of faces, each = list of vertex indices
        self.face_mats = face_mats  # material index per face (into self.mats)
        self.corner_norms = corner_norms  # flat per-corner normals (mm-space)
        self.corner_uvs = corner_uvs      # per-corner (u, v)
        self.mats = mats          # per-model material names (connection order)


def load_parts(fn):
    doc = FBXDoc(fn)
    uid_name = {uid: obj_name(o['name']) for uid, o in doc.objects.items()}
    uid_type = {uid: o['type'] for uid, o in doc.objects.items()}

    model_mats, model_geoms = {}, {}
    for (t, c, p, prop) in doc.conn:
        if t != 'OO':
            continue
        if uid_type.get(c) == 'Material' and uid_type.get(p) == 'Model':
            model_mats.setdefault(p, []).append(uid_name[c])
        elif uid_type.get(c) == 'Geometry' and uid_type.get(p) == 'Model':
            model_geoms.setdefault(p, []).append(c)

    def get_T(model_uid):
        T = [0.0, 0.0, 0.0]
        for cc in doc.objects[model_uid]['node']['children']:
            if cc['name'] != 'Properties70':
                continue
            for p in cc['children']:
                if p['name'] == 'P' and p['props'][0][1] == 'Lcl Translation':
                    T = [x[1] for x in p['props'][4:7]]
        return T

    parts = {}
    for m in doc.by_type('Model'):
        uid = m['uid']
        guids = model_geoms.get(uid, [])
        if not guids:
            continue
        g = doc.objects[guids[0]]['node']
        verts, polys, mat_idx, norms, uvs, uv_idx = [], [], [], [], [], []
        for cc in g['children']:
            if cc['name'] == 'Vertices':
                verts = cc['props'][0][1]
            elif cc['name'] == 'PolygonVertexIndex':
                polys = cc['props'][0][1]
            elif cc['name'] == 'LayerElementMaterial':
                for gc in cc['children']:
                    if gc['name'] == 'Materials':
                        mat_idx = gc['props'][0][1]
            elif cc['name'] == 'LayerElementNormal':
                for gc in cc['children']:
                    if gc['name'] == 'Normals':
                        norms = gc['props'][0][1]
            elif cc['name'] == 'LayerElementUV':
                for gc in cc['children']:
                    if gc['name'] == 'UV':
                        uvs = gc['props'][0][1]
                    if gc['name'] == 'UVIndex':
                        uv_idx = gc['props'][0][1]
        # faces + per-corner lists (corner order == PolygonVertexIndex order)
        faces, face_mats = [], []
        corner_norms, corner_uvs = [], []
        ci = 0
        cur = []
        for k, idx in enumerate(polys):
            if uv_idx:
                u, v = uvs[2 * uv_idx[ci]], uvs[2 * uv_idx[ci] + 1]
            elif uvs:
                u, v = uvs[2 * ci], uvs[2 * ci + 1]
            else:
                u, v = 0.0, 0.0
            nx = norms[3 * ci] if norms else 0.0
            ny = norms[3 * ci + 1] if norms else 1.0
            nz = norms[3 * ci + 2] if norms else 0.0
            corner_uvs.append((u, v))
            corner_norms.append((nx, ny, nz))
            if idx < 0:
                cur.append(-idx - 1)
                faces.append(cur)
                face_mats.append(mat_idx[len(faces) - 1] if len(faces) <= len(mat_idx) else 0)
                cur = []
            else:
                cur.append(idx)
            ci += 1
        parts[obj_name(m['name'])] = Part(obj_name(m['name']), get_T(uid), verts, faces,
                                          face_mats, corner_norms, corner_uvs,
                                          model_mats.get(uid, []))
    return parts


# ---------------------------------------------------------------------------
# mesh building (jbeam space)
# ---------------------------------------------------------------------------
def jbeam_v(part, i, dx=0.0, dy=0.0, dz=DZ):
    """raw vertex i -> jbeam meters (identity X, front -Y, up Z) + calibration."""
    T = part.T
    x = part.verts[3 * i]
    y = part.verts[3 * i + 1]
    z = part.verts[3 * i + 2]
    return ((T[0] + x) * 0.001 + dx, (y - T[2]) * 0.001 + dy, (T[1] + z) * 0.001 + dz)


def build_mesh(part, mesh_name, mat_filter=None, vertex_fn=None, report=None):
    """Triangulate a part into a mesh dict grouped by material.

    vertex_fn(i) -> (x, y, z) jbeam position of raw vertex i
        (default: jbeam_v with the global calibration)
    mat_filter: set of material names to KEEP (None = all)
    """
    vertex_fn = vertex_fn or (lambda i: jbeam_v(part, i))
    all_verts = [vertex_fn(i) for i in range(len(part.verts) // 3)]
    groups = {}      # mat name -> list of tris; tri = [(vi, uvi, ni), ...]
    corner = 0       # running corner index (FBX order) for normals/uv
    for fi, face in enumerate(part.faces):
        mi = part.face_mats[fi] if fi < len(part.face_mats) else 0
        mname = part.mats[mi] if mi < len(part.mats) else f'?{mi}'
        keep = True
        if mat_filter is not None:
            keep = mname in mat_filter
        if keep:
            g = groups.setdefault(mname, [])
            c0 = corner
            # Fan triangulation, written out directly so the k index is
            # correctly scoped to each iteration. The previous code built a
            # tris_here list in an outer loop, then iterated it with an inner
            # loop that reused the outer k variable — so for any face with
            # >3 vertices, every triangle used the LAST k value, generating
            # the same triangle (the second one of the quad) twice and
            # skipping the first triangle entirely. With 99.8% quads in the
            # FBX, this meant 50% of the body's triangles were missing,
            # producing the "shattered / see-through body" symptom in BeamNG.
            for k in range(1, len(face) - 1):
                g.append([(face[0], c0, c0),
                          (face[k], c0 + k, c0 + k),
                          (face[k + 1], c0 + k + 1, c0 + k + 1)])
        corner += len(face)
    # ---- prune unused vertices and corners (rim/tire splits leave most unused) ----
    used_v, used_c = set(), set()
    for tris in groups.values():
        for tri in tris:
            for (vi, ui, ni) in tri:
                used_v.add(vi)
                used_c.add(ui)
    vmap = {vi: k for k, vi in enumerate(sorted(used_v))}
    cmap = {ci: k for k, ci in enumerate(sorted(used_c))}
    verts = [all_verts[vi] for vi in sorted(used_v)]
    corner_norms = [part.corner_norms[ci] for ci in sorted(used_c)]
    corner_uvs = [part.corner_uvs[ci] for ci in sorted(used_c)]
    for tris in groups.values():
        for t_idx, tri in enumerate(tris):
            tris[t_idx] = [(vmap[vi], cmap[ui], cmap[ni]) for (vi, ui, ni) in tri]
    # per-material bbox for the report
    if report is not None:
        for mname in sorted(groups):
            vis = set()
            for tri in groups[mname]:
                for (vi, _, _) in tri:
                    vis.add(vi)
            xs = [verts[i][0] for i in vis]; ys = [verts[i][1] for i in vis]; zs = [verts[i][2] for i in vis]
            report.append(f'      {mname:22s} {len(groups[mname]):5d} tris  '
                          f'X[{min(xs):+.3f},{max(xs):+.3f}] Y[{min(ys):+.3f},{max(ys):+.3f}] Z[{min(zs):+.3f},{max(zs):+.3f}]')
    return {'name': mesh_name, 'verts': verts, 'groups': groups,
            'corner_norms': corner_norms, 'corner_uvs': corner_uvs}


# ---------------------------------------------------------------------------
# DAE writing
# ---------------------------------------------------------------------------
def write_dae(path, meshes):
    effects, materials, geoms, nodes, binds = [], [], [], [], []
    for m in meshes:
        name = m['name']
        nv = len(m['verts'])
        pos_str = ' '.join(f'{x:.4f} {y:.4f} {z:.4f}' for (x, y, z) in m['verts'])
        # gather triangles per material group
        mat_blocks = []
        for mat_name in sorted(m['groups']):
            tris = m['groups'][mat_name]
            p_parts = []
            for tri in tris:
                for (vi, uvi, ni) in tri:
                    p_parts.append(f'{vi} {uvi} {ni}')
            mat_blocks.append((mat_name, len(tris), ' '.join(p_parts)))
        # compacted per-corner arrays (pruned in build_mesh)
        norm_str = ' '.join(f'{n[0]:.4f} {n[1]:.4f} {n[2]:.4f}' for n in m['corner_norms'])
        uv_str = ' '.join(f'{c[0]:.5f} {c[1]:.5f}' for c in m['corner_uvs'])

        tri_xml = []
        bind_mat = []
        for mat_name, ntri, p_str in mat_blocks:
            sym = f'{name}_{abs(hash(mat_name)) % 100000}'
            tri_xml.append(
                f'        <triangles count="{ntri}" material="{sym}">'
                f'<input offset="0" semantic="VERTEX" source="#{name}-vertices"/>'
                f'<input offset="1" semantic="TEXCOORD" source="#{name}-texcoords"/>'
                f'<input offset="2" semantic="NORMAL" source="#{name}-normals"/>'
                f'<p>{p_str}</p></triangles>')
            fx = f'{sym}_fx'
            effects.append(f'    <effect id="{fx}"><profile_COMMON><technique sid="common"><phong>'
                           f'<ambient><color>0.3 0.3 0.3 1</color></ambient>'
                           f'<diffuse><color>0.6 0.6 0.6 1</color></diffuse>'
                           f'<specular><color>0.2 0.2 0.2 1</color></specular>'
                           f'<shininess><float>16</float></shininess>'
                           f'</phong></technique></profile_COMMON></effect>')
            materials.append(f'    <material id="{sym}" name="{mat_name}"><instance_effect url="#{fx}"/></material>')
            bind_mat.append(f'              <instance_material symbol="{sym}" target="#{sym}"/>')

        geoms.append(
            f'    <geometry id="{name}-geom" name="{name}"><mesh>'
            f'<source id="{name}-positions"><float_array id="{name}-positions-array" count="{nv * 3}">{pos_str}</float_array>'
            f'<technique_common><accessor count="{nv}" source="#{name}-positions-array" stride="3">'
            f'<param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/>'
            f'</accessor></technique_common></source>'
            f'<source id="{name}-texcoords"><float_array id="{name}-texcoords-array" count="{len(m["corner_uvs"]) * 2}">{uv_str}</float_array>'
            f'<technique_common><accessor count="{len(m["corner_uvs"])}" source="#{name}-texcoords-array" stride="2">'
            f'<param name="S" type="float"/><param name="T" type="float"/>'
            f'</accessor></technique_common></source>'
            f'<source id="{name}-normals"><float_array id="{name}-normals-array" count="{len(m["corner_norms"]) * 3}">{norm_str}</float_array>'
            f'<technique_common><accessor count="{len(m["corner_norms"])}" source="#{name}-normals-array" stride="3">'
            f'<param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/>'
            f'</accessor></technique_common></source>'
            f'<vertices id="{name}-vertices"><input semantic="POSITION" source="#{name}-positions"/></vertices>'
            + '\n'.join(tri_xml) + '</mesh></geometry>')
        nodes.append(f'      <node id="node_{name}" name="{name}" type="NODE">'
                     f'<instance_geometry url="#{name}-geom"><bind_material><technique_common>'
                     + '\n'.join(bind_mat) +
                     '</technique_common></bind_material></instance_geometry></node>')

    dae = f'''<?xml version="1.0" encoding="utf-8"?>
<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
  <asset>
    <contributor><author>bmwi3 export_i3_parts.py</author><authoring_tool>export_i3_parts.py</authoring_tool></contributor>
    <created>2026-11-10</created><modified>2026-11-10</modified>
    <unit name="meter" meter="1"/><up_axis>Z_UP</up_axis>
  </asset>
  <library_effects>
{chr(10).join(effects)}
  </library_effects>
  <library_materials>
{chr(10).join(materials)}
  </library_materials>
  <library_geometries>
{chr(10).join(geoms)}
  </library_geometries>
  <library_visual_scenes>
    <visual_scene id="scene" name="scene">
{chr(10).join(nodes)}
    </visual_scene>
  </library_visual_scenes>
  <scene><instance_visual_scene url="#scene"/></scene>
</COLLADA>
'''
    with open(path, 'w') as f:
        f.write(dae)
    ntri_total = sum(len(g) for m in meshes for g in m['groups'].values())
    print(f'  {os.path.basename(path):16s} {len(meshes)} meshes, {ntri_total} tris, {len(dae)/1e6:.1f} MB')


# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
def main():
    if not os.path.exists(FBX):
        print(f'ERROR: FBX model not found at {FBX}', file=sys.stderr)
        print('  Place 2014_BMW_i3_LOW.fbx in the assets/ folder, or set BMSI3_FBX env var.', file=sys.stderr)
        sys.exit(1)
    os.makedirs(ART, exist_ok=True)
    os.makedirs(GEN, exist_ok=True)
    parts = load_parts(FBX)
    print(f'Loaded {len(parts)} parts: {", ".join(sorted(parts))}')
    report = []

    # ---------- body.dae ----------
    body_meshes = [
        build_mesh(parts['Body'], 'body', report=report),
        build_mesh(parts['Headlights'], 'headlights', report=report),
        build_mesh(parts['Taillights'], 'taillights', report=report),
        build_mesh(parts['Undercarriage'], 'undercarriage', report=report),
    ]
    write_dae(f'{ART}/body.dae', body_meshes)

    # ---------- interior.dae ----------
    int_meshes = [
        build_mesh(parts['Interior'], 'interior', report=report),
        build_mesh(parts['Dash'], 'dash', report=report),
        build_mesh(parts['Seats'], 'seats', report=report),
    ]
    write_dae(f'{ART}/interior.dae', int_meshes)

    # ---------- doors.dae ----------
    door_meshes = [
        build_mesh(parts['DoorFrLeft'], 'doorFL', report=report),
        build_mesh(parts['DoorFrRight'], 'doorFR', report=report),
        build_mesh(parts['DoorRearLeft'], 'doorRL', report=report),
        build_mesh(parts['DoorRearRight'], 'doorRR', report=report),
    ]
    write_dae(f'{ART}/doors.dae', door_meshes)

    # ---------- wheels.dae ----------
    # rim = everything except tire tread and the simplified in-wheel caliper
    wheel_meshes = []
    for pname, side, axle in (('WheelFrLeft', 'FL', 'F'), ('WheelFrRight', 'FR', 'F'),
                              ('WheelRearLeft', 'RL', 'R'), ('WheelRearRight', 'RR', 'R')):
        dy, dz = AXLE_DELTA[axle]
        rim_mats = set(parts[pname].mats) - {WHEEL_TIRE_MAT, WHEEL_CALIPER_MAT}
        wheel_meshes.append(build_mesh(parts[pname], f'i3_wheel_{side}', mat_filter=rim_mats,
                                        vertex_fn=lambda i, dy=dy, dz=dz: jbeam_v(parts[pname], i, 0.0, dy, dz),
                                        report=report))
        wheel_meshes.append(build_mesh(parts[pname], f'i3_tire_{side}', mat_filter={WHEEL_TIRE_MAT},
                                        vertex_fn=lambda i, dy=dy, dz=dz: jbeam_v(parts[pname], i, 0.0, dy, dz),
                                        report=report))
    for pname, side, axle in (('BrakeFrLeft', 'FL', 'F'), ('BrakeFrRight', 'FR', 'F'),
                              ('BrakeRearLeft', 'RL', 'R'), ('BrakeRearRight', 'RR', 'R')):
        dy, dz = AXLE_DELTA[axle]
        wheel_meshes.append(build_mesh(parts[pname], f'caliper{side}',
                                        vertex_fn=lambda i, dy=dy, dz=dz: jbeam_v(parts[pname], i, 0.0, dy, dz),
                                        report=report))
    write_dae(f'{ART}/wheels.dae', wheel_meshes)

    # ---------- steering.dae ----------
    # centered at origin; +Z along the column toward the driver, flat rim edge on +Y (see steer_v).
    # Derived from the prop frame (int_strw -> dshl column axis), matching the
    # official steer_01a pattern: baseRotation {0,90,180}, axis {0,0,1}.
    axis = vnorm(vsub(DSH_L, INT_STRW))          # down the column (toward dash)
    ez = (-axis[0], -axis[1], -axis[2])          # toward driver
    up = (0.0, 0.0, 1.0)
    ex = vnorm(vsub(up, (ez[0] * vdot(up, ez), ez[1] * vdot(up, ez), ez[2] * vdot(up, ez))))
    ey = vcross(ez, ex)
    print(f'  steering frame: ez={ez} ex={ex} ey={ey}')

    def steer_v(i):
        p = jbeam_v(parts['SteeringWheel'], i)
        d = vsub(p, INT_STRW)
        # Vanilla steer_01a convention (checked on sbr.dae): +Z toward the driver, flat rim edge on +Y.
        # The i3 rim's flat edge lands on +X in the column frame, so the mesh is rolled 90 deg about Z.
        return (vdot(d, ey), -vdot(d, ex), vdot(d, ez))

    steer_mesh = build_mesh(parts['SteeringWheel'], 'i3_steer', vertex_fn=steer_v, report=report)
    write_dae(f'{ART}/steering.dae', [steer_mesh])

    # ---------- summary ----------
    print('\n=== MESH SUMMARY (jbeam-space bboxes) ===')
    all_meshes = body_meshes + int_meshes + door_meshes + wheel_meshes + [steer_mesh]
    for m in all_meshes:
        vs = m['verts']
        xs = [v[0] for v in vs]; ys = [v[1] for v in vs]; zs = [v[2] for v in vs]
        ntri = sum(len(g) for g in m['groups'].values())
        print(f'  {m["name"]:16s} {len(vs):6d}v {ntri:6d}t  X[{min(xs):+.2f},{max(xs):+.2f}] '
              f'Y[{min(ys):+.2f},{max(ys):+.2f}] Z[{min(zs):+.2f},{max(zs):+.2f}]')
    with open(f'{GEN}/parts_export_report.txt', 'w') as f:
        f.write('\n'.join(report))
    print(f'\nper-material report -> {GEN}/parts_export_report.txt')


if __name__ == '__main__':
    main()
