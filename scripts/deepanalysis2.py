#!/usr/bin/env python3
"""Deep FBX parts analysis v2 — built on the CORRECT parser (fbx_parse2).

Produces the complete parts inventory: every Model node with its geometry,
vertex/face counts, per-model material list (connection order, which is what
LayerElementMaterial indices refer to), world-space bounding box, and part
classification. Also dumps material -> texture wiring.

Usage: fbx_deep_analysis2.py <file.fbx> [--json out.json]
"""
import sys, os, json, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fbx_parse2 import FBXDoc


def obj_name(raw):
    """FBX object names look like 'CarPaint\\x00\\x01Material' or 'Model::Body'."""
    s = raw.split('\x00\x01')[0]
    if '::' in s:
        s = s.split('::')[-1]
    return s.strip()


# ---------------- matrix helpers ----------------
def mat_mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]]


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]]


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]


def euler_matrix(rx, ry, rz, order='XYZ'):
    X, Y, Z = rot_x(rx), rot_y(ry), rot_z(rz)
    if order == 'XZY':
        return mat_mul(X, mat_mul(Z, Y))
    if order == 'YZX':
        return mat_mul(Y, mat_mul(Z, X))
    if order == 'YXZ':
        return mat_mul(Y, mat_mul(X, Z))
    if order == 'ZXY':
        return mat_mul(Z, mat_mul(X, Y))
    if order == 'ZYX':
        return mat_mul(Z, mat_mul(Y, X))
    return mat_mul(X, mat_mul(Y, Z))   # XYZ


def xform(M, v):
    x, y, z = v
    return (M[0][0] * x + M[0][1] * y + M[0][2] * z + M[0][3],
            M[1][0] * x + M[1][1] * y + M[1][2] * z + M[1][3],
            M[2][0] * x + M[2][1] * y + M[2][2] * z + M[2][3])


# ---------------- model transform extraction ----------------
def model_transform(doc, model_obj):
    t = [0.0, 0.0, 0.0]; r = [0.0, 0.0, 0.0]; s = [1.0, 1.0, 1.0]
    geo_t = [0.0, 0.0, 0.0]; geo_r = [0.0, 0.0, 0.0]
    pre_r = [0.0, 0.0, 0.0]
    order = 'XYZ'
    extra = {}
    for cc in model_obj['node']['children']:
        if cc['name'] != 'Properties70':
            continue
        for p in cc['children']:
            if p['name'] != 'P' or len(p['props']) < 4:
                continue
            pname = p['props'][0][1]
            # P layout: [name, type, label, flag, v1, v2, v3]  -> values at [4:7]
            vals = [x[1] for x in p['props'][4:7] if x[0] in ('D', 'F')]
            if pname == 'Lcl Translation' and len(vals) == 3:
                t = vals
            elif pname == 'Lcl Rotation' and len(vals) == 3:
                r = vals
            elif pname == 'Lcl Scaling' and len(vals) == 3:
                s = vals
            elif pname == 'GeometricTranslation' and len(vals) == 3:
                geo_t = vals
            elif pname == 'GeometricRotation' and len(vals) == 3:
                geo_r = vals
            elif pname == 'RotationOrder' and len(p['props']) > 5:
                order = ['XYZ', 'XZY', 'YZX', 'YXZ', 'ZXY', 'ZYX'][int(p['props'][4][1])]
            elif pname == 'PreRotation' and len(vals) == 3:
                pre_r = vals
            elif pname in ('PreRotation', 'PostRotation', 'RotationPivot', 'ScalingPivot',
                           'RotationOffset', 'ScalingOffset') and vals and any(abs(v) > 1e-9 for v in vals):
                extra[pname] = vals
    return t, r, s, pre_r, geo_t, geo_r, order, extra


def geometry_stats(geom_node):
    g = {'verts': [], 'polys': [], 'mat_indices': [], 'normals': [], 'uvs': [],
         'faces': None, 'mat_mapping': None, 'has_skin': False}
    for cc in geom_node['children']:
        if cc['name'] == 'Vertices' and cc['props']:
            g['verts'] = cc['props'][0][1]
        elif cc['name'] == 'PolygonVertexIndex' and cc['props']:
            g['polys'] = cc['props'][0][1]
        elif cc['name'] == 'LayerElementMaterial':
            for gc in cc['children']:
                if gc['name'] == 'MappingInformationType' and gc['props']:
                    g['mat_mapping'] = gc['props'][0][1]
                if gc['name'] == 'Materials' and gc['props']:
                    g['mat_indices'] = gc['props'][0][1]
        elif cc['name'] == 'LayerElementNormal':
            for gc in cc['children']:
                if gc['name'] == 'Normals' and gc['props']:
                    g['normals'] = gc['props'][0][1]
        elif cc['name'] == 'LayerElementUV':
            for gc in cc['children']:
                if gc['name'] == 'UV' and gc['props']:
                    g['uvs'] = gc['props'][0][1]
        elif cc['name'] == 'Deformer':
            g['has_skin'] = True
    faces, cur = [], []
    for idx in g['polys']:
        if idx < 0:
            cur.append(-idx - 1)
            faces.append(cur)
            cur = []
        else:
            cur.append(idx)
    if cur:
        faces.append(cur)
    g['faces'] = faces
    return g


PART_KEYWORDS = [
    ('wheel', ['wheel', 'tyre', 'tire', 'reifen']),
    ('steering', ['steer', 'lenk']),
    ('door', ['door', 'tuer', 'tür']),
    ('mirror', ['mirror', 'spiegel']),
    ('seat', ['seat', 'sitz']),
    ('glass', ['glass', 'windshield', 'winscreen', 'window', 'scheibe', 'glas']),
    ('hood', ['hood', 'bonnet', 'haube']),
    ('trunk', ['trunk', 'tailgate', 'boot', 'heckklappe']),
    ('bumper', ['bumper', 'stossf', 'stoßf', 'schuerze', 'schürze']),
    ('light', ['light', 'lamp', 'schein', 'headlight', 'taillight', 'blink']),
    ('interior', ['interior', 'innen', 'cabin', 'cockpit', 'dashboard', 'dash', 'iplane']),
    ('body', ['body', 'carosserie', 'karosserie', 'chassis', 'shell', 'frame']),
    ('badge', ['logo', 'badge', 'emblem', 'lettering', 'schriftzug']),
    ('plate', ['plate', 'kennzeichen']),
    ('roof', ['roof', 'dach']),
    ('fender', ['fender', 'kotfl', 'arch']),
    ('grille', ['grille', 'niere', 'gitter']),
    ('exhaust', ['exhaust', 'auspuff']),
    ('battery', ['battery', 'akku', 'batterie', 'cell']),
    ('motor', ['motor', 'engine', 'antrieb']),
    ('suspension', ['suspension', 'feder', 'dampfer', 'dämpfer', 'shock', 'strut', 'axle', 'achse']),
    ('belt', ['belt', 'gurt']),
    ('floor', ['floor', 'boden', 'floorpan']),
]


def classify(name):
    ln = name.lower()
    for cat, kws in PART_KEYWORDS:
        for kw in kws:
            if kw in ln:
                return cat
    return 'other'


def main():
    fn = sys.argv[1]
    json_out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None

    doc = FBXDoc(fn)
    gs = doc.global_settings
    print(f'=== {os.path.basename(fn)} ===')
    print(f'FBX version: {doc.version}')
    print(f'UpAxis={gs.get("UpAxis")}/{gs.get("UpAxisSign")}  FrontAxis={gs.get("FrontAxis")}/{gs.get("FrontAxisSign")}  '
          f'CoordAxis={gs.get("CoordAxis")}/{gs.get("CoordAxisSign")}  UnitScale={gs.get("UnitScaleFactor")}')

    models = doc.by_type('Model')
    geoms = doc.by_type('Geometry')
    materials = doc.by_type('Material')
    textures = doc.by_type('Texture')
    videos = doc.by_type('Video')
    attrs = doc.by_type('NodeAttribute')
    print(f'Objects: {len(models)} Models, {len(attrs)} NodeAttributes, {len(geoms)} Geometries, '
          f'{len(materials)} Materials, {len(textures)} Textures, {len(videos)} Videos')
    print(f'Connections: {len(doc.conn)} total')

    # ---------- connections graph ----------
    name_of = {uid: obj_name(o['name']) for uid, o in doc.objects.items()}
    type_of = {uid: o['type'] for uid, o in doc.objects.items()}
    model_mats, model_geoms, model_parent, geom_owner, model_attr = {}, {}, {}, {}, {}
    mat_tex = {}
    for (ctype, child, parent, prop) in doc.conn:
        if ctype == 'OO':
            ct, pt = type_of.get(child), type_of.get(parent)
            if ct == 'Material' and pt == 'Model':
                model_mats.setdefault(parent, []).append(name_of[child])
            elif ct == 'Geometry' and pt == 'Model':
                model_geoms.setdefault(parent, []).append(child)
                geom_owner[child] = parent
            elif ct == 'Model' and pt == 'Model':
                model_parent[child] = parent
            elif ct == 'NodeAttribute' and pt == 'Model':
                model_attr[parent] = child
        elif ctype in ('OP', 'PO'):
            ct, pt = type_of.get(child), type_of.get(parent)
            if pt == 'Material' and ct == 'Texture':
                mat_tex.setdefault(name_of[parent], []).append((prop, name_of[child]))

    # texture rel files
    tex_rel = {}
    for t in textures:
        for cc in t['node']['children']:
            if cc['name'] == 'RelativeFilename' and cc['props']:
                tex_rel[obj_name(t['name'])] = cc['props'][0][1]
    vid_rel = {}
    for v in videos:
        for cc in v['node']['children']:
            if cc['name'] == 'RelativeFilename' and cc['props']:
                vid_rel[obj_name(v['name'])] = cc['props'][0][1]

    # ---------- materials ----------
    print('\n=== MATERIALS ===')
    for i, m in enumerate(materials):
        n = obj_name(m['name'])
        texs = mat_tex.get(n, [])
        tx = ', '.join(f'{p.split("|")[-1]}={tex_rel.get(tn, vid_rel.get(tn, "?"))}' for p, tn in texs)
        print(f'  [{i:2d}] {n:22s} {tx}')

    # ---------- world matrices ----------
    world_cache = {}

    def world_matrix(uid):
        if uid in world_cache:
            return world_cache[uid]
        obj = doc.objects[uid]
        t, r, s, pre_r, geo_t, geo_r, order, extra = model_transform(doc, obj)
        S = [[s[0], 0, 0, 0], [0, s[1], 0, 0], [0, 0, s[2], 0], [0, 0, 0, 1]]
        R = euler_matrix(math.radians(r[0]), math.radians(r[1]), math.radians(r[2]), order)
        Rpre = euler_matrix(math.radians(pre_r[0]), math.radians(pre_r[1]), math.radians(pre_r[2]))
        T = [[1, 0, 0, t[0]], [0, 1, 0, t[1]], [0, 0, 1, t[2]], [0, 0, 0, 1]]
        # FBX local matrix (pivots are zero): T · Rpre · R · S
        M = mat_mul(mat_mul(mat_mul(T, Rpre), R), S)
        p = model_parent.get(uid)
        if p is not None:
            M = mat_mul(world_matrix(p), M)
        world_cache[uid] = M
        return M

    # ---------- hierarchy walk ----------
    report = {'file': os.path.basename(fn), 'version': doc.version,
              'unit_scale': gs.get('UnitScaleFactor'), 'parts': []}
    roots = [m for m in models if m['uid'] not in model_parent]

    def emit(mobj, depth):
        uid = mobj['uid']
        name = obj_name(mobj['name'])
        t, r, s, pre_r, geo_t, geo_r, order, extra = model_transform(doc, mobj)
        mats = model_mats.get(uid, [])
        guids = model_geoms.get(uid, [])
        M = world_matrix(uid)
        G = [[1, 0, 0, geo_t[0]], [0, 1, 0, geo_t[1]], [0, 0, 1, geo_t[2]], [0, 0, 0, 1]]
        MG = mat_mul(M, G)
        entry = {'name': name, 'depth': depth, 'translation': t, 'rotation': r, 'scale': s,
                 'geometric_translation': geo_t, 'rotation_order': order,
                 'nonzero_pivots': extra, 'materials': mats, 'geometries': [],
                 'category': classify(name)}
        for guid in guids:
            gobj = doc.objects[guid]
            g = geometry_stats(gobj['node'])
            nv = len(g['verts']) // 3
            vs = g['verts']
            bmin = [min(vs[i::3]) for i in range(3)]
            bmax = [max(vs[i::3]) for i in range(3)]
            wbmin = [1e30] * 3; wbmax = [-1e30] * 3
            for i in range(0, len(vs), 3):
                wx, wy, wz = xform(MG, (vs[i], vs[i + 1], vs[i + 2]))
                for k, w in enumerate((wx, wy, wz)):
                    if w < wbmin[k]: wbmin[k] = w
                    if w > wbmax[k]: wbmax[k] = w
            per_mat = {}
            if g['mat_indices']:
                for fi in range(len(g['faces'])):
                    mi = g['mat_indices'][fi] if fi < len(g['mat_indices']) else 0
                    mn = mats[mi] if mi < len(mats) else f'?{mi}'
                    per_mat[mn] = per_mat.get(mn, 0) + 1
            entry['geometries'].append({
                'name': obj_name(gobj['name']), 'verts': nv, 'faces': len(g['faces']),
                'mat_mapping': g['mat_mapping'], 'has_uvs': bool(g['uvs']),
                'has_normals': bool(g['normals']), 'has_skin': g['has_skin'],
                'bbox_min': bmin, 'bbox_max': bmax,
                'world_bbox_min': wbmin, 'world_bbox_max': wbmax,
                'world_centroid': [(wbmin[k] + wbmax[k]) / 2 for k in range(3)],
                'face_count_per_material': per_mat})
        report['parts'].append(entry)
        pad = '  ' * depth
        flag = ' ★' if entry['geometries'] else ''
        print(f'{pad}[{entry["category"]:9s}] "{name}" T=({t[0]:8.2f},{t[1]:8.2f},{t[2]:8.2f}) '
              f'R=({r[0]:6.1f},{r[1]:6.1f},{r[2]:6.1f}){flag}')
        if extra:
            print(f'{pad}   !! non-zero pivots/offsets: {extra}')
        for g in entry['geometries']:
            w = g['world_centroid']; mn, mx = g['world_bbox_min'], g['world_bbox_max']
            print(f'{pad}  └─ mesh "{g["name"]}": {g["verts"]}v {g["faces"]}f uv={g["has_uvs"]} '
                  f'norm={g["has_normals"]} skin={g["has_skin"]} matmap={g["mat_mapping"]}')
            print(f'{pad}     world: X[{mn[0]:9.1f},{mx[0]:9.1f}] Y[{mn[1]:9.1f},{mx[1]:9.1f}] '
                  f'Z[{mn[2]:9.1f},{mx[2]:9.1f}] centroid=({w[0]:8.1f},{w[1]:8.1f},{w[2]:8.1f})')
            for mn2, cnt in sorted(g['face_count_per_material'].items(), key=lambda kv: -kv[1]):
                print(f'{pad}     · {mn2}: {cnt} faces')
        return entry

    def walk(mobj, depth):
        emit(mobj, depth)
        for cm in models:
            if model_parent.get(cm['uid']) == mobj['uid']:
                walk(cm, depth + 1)

    print('\n=== FULL SCENE HIERARCHY (raw FBX units; world-space bboxes) ===')
    for r in roots:
        walk(r, 0)

    orphans = [g for g in geoms if g['uid'] not in geom_owner]
    if orphans:
        print('\n=== GEOMETRIES WITHOUT MODEL ===')
        for gobj in orphans:
            g = geometry_stats(gobj['node'])
            print(f'  "{obj_name(gobj["name"])}": {len(g["verts"])//3}v {len(g["faces"])}f')

    print('\n=== PARTS SUMMARY (mesh models, sorted by verts) ===')
    rows = []
    for p in report['parts']:
        for g in p['geometries']:
            rows.append((p, g))
    rows.sort(key=lambda pg: -pg[1]['verts'])
    for p, g in rows:
        c = g['world_centroid']
        print(f'  {p["category"]:9s} | {g["verts"]:6d}v {g["faces"]:6d}f | '
              f'c=({c[0]:8.1f},{c[1]:8.1f},{c[2]:8.1f}) | "{p["name"]}"')

    if json_out:
        with open(json_out, 'w') as f:
            json.dump(report, f, indent=1)
        print(f'\nJSON -> {json_out}')


if __name__ == '__main__':
    main()
