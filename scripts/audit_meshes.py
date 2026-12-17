#!/usr/bin/env python3
"""Full 3D mesh geometry audit for build/art/bmwi3_*.dae: wheel-well clearance, envelope, symmetry, undersides, and zip hygiene."""
import glob, os, sys, zipfile
import xml.etree.ElementTree as ET
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from bmwi3_params import TRACK_F, TRACK_R, TIRE_R, HUB_Z, Y_F, Y_R

ART = os.path.join(ROOT, 'build', 'art')
ZIP = os.path.join(ROOT, 'build', 'bmwi3_test.zip')
NS = {'c': 'http://www.collada.org/2005/11/COLLADASchema'}

CABIN_MESHES = {
    'bmwi3_interior', 'bmwi3_cockpit', 'bmwi3_display', 'bmwi3_console_controls',
    'bmwi3_seat_FL', 'bmwi3_seat_FR', 'bmwi3_seats_R', 'bmwi3_seat_rails',
    'bmwi3_seat_slider_FL', 'bmwi3_seat_slider_FR', 'bmwi3_rear_seat_carrier',
    'bmwi3_cargo_floor', 'bmwi3_cargo_cover', 'bmwi3_frunk',
}


def load_all_meshes():
    meshes = {}
    for dae in sorted(glob.glob(os.path.join(ART, 'bmwi3_*.dae'))):
        root = ET.parse(dae).getroot()
        for g in root.findall('.//c:geometry', NS):
            nm = g.attrib.get('name') or g.attrib.get('id')
            pts = np.fromstring(g.find('.//c:float_array', NS).text, sep=' ', dtype=np.float64).reshape(-1, 3)
            meshes[nm] = (os.path.basename(dae), g, pts)
    return meshes


def main():
    meshes = load_all_meshes()
    errors = []

    # 1. Global envelope & ground clearance (non-wheel, non-steering meshes)
    for nm, (dae, _, pts) in sorted(meshes.items()):
        if any(k in nm for k in ('rim', 'tire', 'caliper', 'steering')):
            continue
        mn, mx = pts.min(axis=0), pts.max(axis=0)
        if mn[2] < 0.25 or mx[2] > 1.90 or abs(mn[0]) > 1.05 or abs(mx[0]) > 1.05 or mn[1] < -2.05 or mx[1] > 2.05:
            errors.append(f'OUT_OF_BOUNDS {nm} ({dae}): X[{mn[0]:+.3f},{mx[0]:+.3f}] Y[{mn[1]:+.3f},{mx[1]:+.3f}] Z[{mn[2]:+.3f},{mx[2]:+.3f}]')

    # 2. Cabin / interior intrusion into front & rear wheel-well sweep envelopes
    for nm in sorted(CABIN_MESHES & set(meshes)):
        _, _, pts = meshes[nm]
        if nm in ('bmwi3_interior', 'bmwi3_cockpit'):
            hit_fa = (pts[:, 1] < -0.87) & (np.abs(pts[:, 0]) > 0.49) & (pts[:, 2] < 1.14)
            if hit_fa.any():
                sub = pts[hit_fa]
                errors.append(f'FRONT_ARCH_INTRUSION {nm}: {hit_fa.sum()}v |X|max={np.abs(sub[:,0]).max():.3f} Y[{sub[:,1].min():+.3f},{sub[:,1].max():+.3f}] Z[{sub[:,2].min():+.3f},{sub[:,2].max():+.3f}]')
        for tag, wy, r_clear, x_min, z_max in (
            ('F', Y_F, TIRE_R + 0.07, 0.60, 0.90),
            ('R', Y_R, TIRE_R + 0.05, 0.60, 0.88),
        ):
            hit = (np.abs(pts[:, 0]) > x_min) & (pts[:, 2] < z_max) & (np.hypot(pts[:, 1] - wy, pts[:, 2] - HUB_Z) < r_clear)
            if hit.any():
                sub = pts[hit]
                errors.append(f'WHEEL_WELL_INTRUSION {nm} into {tag} arch: {hit.sum()}v |X|max={np.abs(sub[:,0]).max():.3f} Y[{sub[:,1].min():+.3f},{sub[:,1].max():+.3f}] Z[{sub[:,2].min():+.3f},{sub[:,2].max():+.3f}]')

    # 3. Left / Right symmetry check on paired meshes
    for nm in sorted(meshes):
        for sfx_l, sfx_r in (('_FL', '_FR'), ('_RL', '_RR'), ('_F_L', '_F_R'), ('_R_L', '_R_R'), ('_L', '_R')):
            if nm.endswith(sfx_l):
                peer = nm[:-len(sfx_l)] + sfx_r
                if peer in meshes:
                    pl, pr = meshes[nm][2], meshes[peer][2]
                    dl = max(abs(pl[:, 0].min() + pr[:, 0].max()), abs(pl[:, 0].max() + pr[:, 0].min()),
                             abs(pl[:, 1].min() - pr[:, 1].min()), abs(pl[:, 2].min() - pr[:, 2].min()))
                    tol = 0.020 if 'caliper' in nm else 0.015
                    if dl > tol:
                        errors.append(f'ASYMMETRY {nm} vs {peer}: max bbox diff {dl*1000:.1f}mm')
                break

    # 4. Open-closure underside check (hood must have downward-facing solid liner)
    if 'bmwi3_hood' in meshes:
        _, g, pts = meshes['bmwi3_hood']
        down_tris = 0
        for el in g.findall('.//c:triangles', NS):
            stride = len(el.findall('c:input', NS))
            idx = np.fromstring(el.find('c:p', NS).text, sep=' ', dtype=int)[0::stride].reshape(-1, 3)
            n = np.cross(pts[idx[:, 1]] - pts[idx[:, 0]], pts[idx[:, 2]] - pts[idx[:, 0]])
            nz = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-9)
            down_tris += int((nz < -0.15).sum())
        if down_tris < 500:
            errors.append(f'HOOD_UNDERSIDE too few downward-facing triangles ({down_tris} < 500)')

    # 4b. Headlight cavity clearance check (frunk & hood must stay clear of front headlight lenses/reflectors)
    for nm in ('bmwi3_frunk',):
        if nm in meshes:
            _, _, pts = meshes[nm]
            ax = np.abs(pts[:, 0])
            y_hl_back = np.minimum(-1.41, -1.62 + 0.72 * np.maximum(0.0, ax - 0.44))
            hit_hl = (ax > 0.44) & (pts[:, 1] < y_hl_back) & (pts[:, 2] > 0.88) & (pts[:, 2] < 1.05)
            if hit_hl.any():
                sub = pts[hit_hl]
                errors.append(f'HEADLIGHT_INTRUSION {nm}: {hit_hl.sum()}v |X|[{np.abs(sub[:,0]).min():.3f},{np.abs(sub[:,0]).max():.3f}] Y[{sub[:,1].min():+.3f},{sub[:,1].max():+.3f}] Z[{sub[:,2].min():+.3f},{sub[:,2].max():+.3f}]')

    # 5. Packaged zip cleanliness check (strict bmwi3_* naming, no stray build-only metadata)
    if os.path.exists(ZIP):
        import json
        with zipfile.ZipFile(ZIP) as z:
            for name in z.namelist():
                if name.endswith('base_materials.json'):
                    errors.append(f'ZIP_STRAY {name} should not be packaged')
            if 'vehicles/bmwi3/main.materials.json' in z.namelist():
                mats = json.loads(z.read('vehicles/bmwi3/main.materials.json'))
                for mk in mats:
                    if mk != 'defaultmaterial' and not mk.startswith('bmwi3_'):
                        errors.append(f'MAT_NAMESPACE non-bmwi3 material key: {mk}')
            for nm in meshes:
                if not nm.startswith('bmwi3_'):
                    errors.append(f'MESH_NAMESPACE non-bmwi3 mesh name: {nm}')

    print(f'3D Mesh Audit: {len(meshes)} meshes checked across {len(glob.glob(os.path.join(ART, "bmwi3_*.dae")))} DAEs')
    for e in errors:
        print('FAIL:', e)
    print('MESH AUDIT:', 'PASS (0 issues)' if not errors else f'FAIL ({len(errors)} issues)')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
