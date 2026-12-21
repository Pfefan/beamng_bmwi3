#!/usr/bin/env python3
"""Procedural 3D BMW i3s / 0330 Sports Package Style 431 open double-spoke rim generator.

Builds coaxial Collada-ready mesh dicts (compatible with export_i3_parts.write_dae) for:
  - Style 431 Bi-Color (026N): diamond-cut silver flared spokes + gloss-black sides/barrel + BMW cap
  - Style 431 Jet Black (026K): full gloss jet-black open flared spokes + BMW cap

Geometry matches real BMW Style 431 (5.5Jx20 F / 6.0Jx20 R, 5x112 mm PCD, 280 mm brake rotor):
  - 5 pairs of open flared "dog-leg" double-spokes with wide open windows between pairs
  - 5 open recessed lug-bolt pockets aligned between each twin-spoke pair at r = 56 mm (5x112 PCD)
  - Standard black/silver BMW center cap (no blue i-ring on Style 431)
"""

import math
import numpy as np

# Exact BMW roundel UV window inside WheelBMP.jpg (3072x3072)
LOGO_U0 = 0.4147
LOGO_V0 = 0.4906
LOGO_R_UV = 0.0695


class _MeshBuilder:
    def __init__(self, hub_x, hub_y, hub_z, side_sign):
        self.hx = float(hub_x)
        self.hy = float(hub_y)
        self.hz = float(hub_z)
        self.sign = 1.0 if side_sign >= 0 else -1.0
        self.verts = []
        self.norms = []
        self.uvs = []
        self.groups = {}

    def _to_world(self, u, v, x_ax):
        return (self.hx + self.sign * x_ax, self.hy + u, self.hz + v)

    def _n_to_world(self, nu, nv, nx):
        nx_w = self.sign * nx
        ln = math.sqrt(nx_w * nx_w + nu * nu + nv * nv)
        if ln < 1e-9:
            return (self.sign, 0.0, 0.0)
        return (nx_w / ln, nu / ln, nv / ln)

    def add_tri(self, p0, p1, p2, mat, n0=None, n1=None, n2=None, uv0=(0.0, 0.0), uv1=(0.0, 0.0), uv2=(0.0, 0.0)):
        w0 = self._to_world(*p0)
        w1 = self._to_world(*p1)
        w2 = self._to_world(*p2)
        if self.sign < 0:
            w1, w2 = w2, w1
            n1, n2 = n2, n1
            uv1, uv2 = uv2, uv1

        if n0 is None or n1 is None or n2 is None:
            e1 = (w1[0] - w0[0], w1[1] - w0[1], w1[2] - w0[2])
            e2 = (w2[0] - w0[0], w2[1] - w0[1], w2[2] - w0[2])
            cx = e1[1] * e2[2] - e1[2] * e2[1]
            cy = e1[2] * e2[0] - e1[0] * e2[2]
            cz = e1[0] * e2[1] - e1[1] * e2[0]
            ln = math.sqrt(cx * cx + cy * cy + cz * cz) or 1.0
            fn = (cx / ln, cy / ln, cz / ln)
            wn0 = wn1 = wn2 = fn
        else:
            wn0 = self._n_to_world(*n0)
            wn1 = self._n_to_world(*n1)
            wn2 = self._n_to_world(*n2)

        vi0 = len(self.verts)
        self.verts.extend((w0, w1, w2))
        ni0 = len(self.norms)
        self.norms.extend((wn0, wn1, wn2))
        ui0 = len(self.uvs)
        self.uvs.extend((uv0, uv1, uv2))
        self.groups.setdefault(mat, []).append([
            (vi0, ui0, ni0),
            (vi0 + 1, ui0 + 1, ni0 + 1),
            (vi0 + 2, ui0 + 2, ni0 + 2),
        ])

    def add_quad(self, p0, p1, p2, p3, mat, n0=None, n1=None, n2=None, n3=None,
                 uv0=(0.0, 0.0), uv1=(1.0, 0.0), uv2=(1.0, 1.0), uv3=(0.0, 1.0)):
        self.add_tri(p0, p1, p2, mat, n0, n1, n2, uv0, uv1, uv2)
        self.add_tri(p0, p2, p3, mat, n0, n2, n3, uv0, uv2, uv3)

    def add_revolved_band(self, profile, n_seg, mat, a_start=0.0, a_end=2.0 * math.pi):
        """Revolve list of (r, x_ax) points around wheel axis with exact outward normals."""
        for i in range(n_seg):
            a0 = a_start + (a_end - a_start) * i / n_seg
            a1 = a_start + (a_end - a_start) * (i + 1) / n_seg
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            for j in range(len(profile) - 1):
                r0, x0 = profile[j]
                r1, x1 = profile[j + 1]
                dr, dx = r1 - r0, x1 - x0
                # Exact right-hand outward normal for p0=(r0@a0), p1=(r1@a0), p2=(r1@a1)
                nr, nx = -dx, dr
                p0 = (r0 * c0, r0 * s0, x0)
                p1 = (r1 * c0, r1 * s0, x1)
                p2 = (r1 * c1, r1 * s1, x1)
                p3 = (r0 * c1, r0 * s1, x0)
                n_a0 = (nr * c0, nr * s0, nx)
                n_a1 = (nr * c1, nr * s1, nx)
                self.add_quad(p0, p1, p2, p3, mat, n_a0, n_a0, n_a1, n_a1)

    def build(self, name):
        return {
            'name': name,
            'verts': self.verts,
            'groups': self.groups,
            'corner_norms': self.norms,
            'corner_uvs': self.uvs,
        }


def build_style431_rim(mesh_name, hub_x, hub_y, hub_z, side_sign, rim_width, jet_black=False):
    """Generate a single 20-inch Style 431 open-spoke rim + 280 mm brake rotor."""
    b = _MeshBuilder(hub_x, hub_y, hub_z, side_sign)

    m_face = 'bmwi3_w431_jetblack' if jet_black else 'bmwi3_w431_silver'
    m_dark = 'bmwi3_w431_jetblack' if jet_black else 'bmwi3_w431_black'
    m_cap_ring = 'bmwi3_w431_silver'
    m_logo = 'bmwi3_w428_WheelLogo'
    m_rotor = 'bmwi3_w431_rotor'
    m_lug = 'bmwi3_w431_lug'

    hw = 0.5 * rim_width   # ~0.080 m (F) / ~0.086 m (R)
    r_bead = 0.2600        # 20-inch bead outer radius matching bmwi3_tire431
    x_face_lip = hw - 0.002
    x_hub_c = hw - 0.014

    # 1. Outer machined silver rim lip ring
    b.add_revolved_band([
        (0.2495, x_face_lip - 0.0025),
        (0.2515, x_face_lip),
        (0.2585, x_face_lip),
        (r_bead, x_face_lip - 0.003),
    ], 72, m_face)

    # 2. Gloss-black inner barrel (outer step -> deep barrel -> inner bead flange)
    b.add_revolved_band([
        (r_bead, x_face_lip - 0.003),
        (r_bead, -hw + 0.004),
        (0.2450, -hw),
        (0.2375, -hw + 0.003),
        (0.2375, x_face_lip - 0.036),
        (0.2420, x_face_lip - 0.020),
        (0.2465, x_face_lip - 0.008),
        (0.2495, x_face_lip - 0.0025),
    ], 72, m_dark)

    # 3. Center hub face with TRUE OPEN CUTOUTS for the 5 lug-bolt wells
    # Inner machined collar around BMW center cap (r = 0.0335..0.0435 m)
    b.add_revolved_band([
        (0.0335, x_hub_c + 0.0010),
        (0.0435, x_hub_c + 0.0012),
    ], 60, m_face)
    # 5 machined hub sectors between the 5 lug holes (each lug hole is at k*72 deg, angular half-width ~12 deg)
    for k in range(5):
        a0 = math.radians(k * 72.0 + 13.5)
        a1 = math.radians((k + 1) * 72.0 - 13.5)
        b.add_revolved_band([
            (0.0435, x_hub_c + 0.0012),
            (0.0680, x_hub_c + 0.0028),
        ], 8, m_face, a_start=a0, a_end=a1)
        # Machined rim of hub around lug hole outer edge (r = 0.066..0.070)
        b.add_revolved_band([
            (0.0680, x_hub_c + 0.0028),
            (0.0735, x_hub_c - 0.0080),
        ], 8, m_dark, a_start=a0, a_end=a1)

    # Solid gloss-black hub backing plate behind the lug pockets (so nothing sees through the hub center)
    b.add_revolved_band([
        (0.0335, x_hub_c - 0.0110),
        (0.0735, x_hub_c - 0.0110),
        (0.0735, -0.024),
        (0.0335, -0.024),
    ], 60, m_dark)

    # 4. Standard BMW Center Cap (silver bezel + crisp BMW roundel, no blue i-ring on Style 431)
    b.add_revolved_band([
        (0.0295, x_hub_c + 0.0026),
        (0.0335, x_hub_c + 0.0010),
    ], 36, m_cap_ring)
    n_cap = 32
    x_cap = x_hub_c + 0.0026
    r_cap = 0.0298
    for i in range(n_cap):
        a0 = 2.0 * math.pi * i / n_cap
        a1 = 2.0 * math.pi * (i + 1) / n_cap
        p_c = (0.0, 0.0, x_cap + 0.0010)
        p_0 = (r_cap * math.cos(a0), r_cap * math.sin(a0), x_cap)
        p_1 = (r_cap * math.cos(a1), r_cap * math.sin(a1), x_cap)
        uv_c = (LOGO_U0, LOGO_V0)
        uv_0 = (LOGO_U0 + LOGO_R_UV * math.cos(a0), LOGO_V0 + LOGO_R_UV * math.sin(a0))
        uv_1 = (LOGO_U0 + LOGO_R_UV * math.cos(a1), LOGO_V0 + LOGO_R_UV * math.sin(a1))
        b.add_tri(p_c, p_0, p_1, m_logo, (0, 0, 1), (0, 0, 1), (0, 0, 1), uv_c, uv_0, uv_1)

    # 5. Five visible recessed lug-bolt pockets + steel lug bolts (5x112 PCD -> r_bolt = 0.056 m)
    r_pcd = 0.056
    r_lug_out = 0.0115
    r_lug_in = 0.0074
    n_lug = 16
    for k in range(5):
        ang = math.radians(k * 72.0)
        lu, lv = r_pcd * math.cos(ang), r_pcd * math.sin(ang)
        x_top = x_hub_c + 0.0022
        x_bot = x_hub_c - 0.0105
        for i in range(n_lug):
            t0 = 2.0 * math.pi * i / n_lug
            t1 = 2.0 * math.pi * (i + 1) / n_lug
            c0, s0 = math.cos(t0), math.sin(t0)
            c1, s1 = math.cos(t1), math.sin(t1)
            # Inward-facing dark bevel wall of lug pocket
            b.add_quad(
                (lu + r_lug_out * c0, lv + r_lug_out * s0, x_top),
                (lu + r_lug_out * c1, lv + r_lug_out * s1, x_top),
                (lu + r_lug_in * c1,  lv + r_lug_in * s1,  x_bot),
                (lu + r_lug_in * c0,  lv + r_lug_in * s0,  x_bot),
                m_dark,
            )
            # Metallic lug bolt head recessed inside pocket
            b.add_tri(
                (lu, lv, x_bot + 0.0040),
                (lu + r_lug_in * c0, lv + r_lug_in * s0, x_bot + 0.0018),
                (lu + r_lug_in * c1, lv + r_lug_in * s1, x_bot + 0.0018),
                m_lug,
            )

    # 6. Five pairs of iconic Style 431 open flared "dog-leg" double-spokes
    # Radial profile: (r, w_in_face, w_out_face, x_front, depth, skirt_in, skirt_out)
    spoke_stations = [
        (0.062, 0.0130, 0.0235, x_hub_c + 0.0024, 0.020, 0.0024, 0.0052),
        (0.095, 0.0114, 0.0228, x_hub_c + 0.0042, 0.020, 0.0026, 0.0055),
        (0.140, 0.0110, 0.0238, x_hub_c + 0.0074, 0.019, 0.0028, 0.0062),
        (0.165, 0.0115, 0.0285, x_hub_c + 0.0094, 0.018, 0.0030, 0.0072),
        (0.192, 0.0128, 0.0415, x_hub_c + 0.0110, 0.018, 0.0032, 0.0075),  # signature outer flare!
        (0.222, 0.0142, 0.0468, x_hub_c + 0.0122, 0.017, 0.0032, 0.0070),
        (0.251, 0.0154, 0.0505, x_face_lip,       0.016, 0.0030, 0.0065),
    ]

    for k in range(5):
        base_ang = math.radians(k * 72.0)
        ca, sa = math.cos(base_ang), math.sin(base_ang)

        def to_uv(r, w, x):
            return (r * ca - w * sa, r * sa + w * ca, x)

        for s_mir in (-1.0, 1.0):
            rings = []
            for r, wi, wo, xf, dep, ski, sko in spoke_stations:
                p_fi = to_uv(r, s_mir * wi, xf)
                p_fo = to_uv(r, s_mir * wo, xf)
                p_bo = to_uv(r, s_mir * (wo + sko), xf - dep)
                p_bi = to_uv(r, s_mir * max(0.0055, wi - ski), xf - dep)
                rings.append((p_fi, p_fo, p_bo, p_bi))

            for j in range(len(rings) - 1):
                fi0, fo0, bo0, bi0 = rings[j]
                fi1, fo1, bo1, bi1 = rings[j + 1]
                # For s_mir > 0: +r x +w = +x_ax (outward front face: fi0 -> fi1 -> fo1 -> fo0)
                if s_mir > 0:
                    b.add_quad(fi0, fi1, fo1, fo0, m_face)
                    b.add_quad(fo0, fo1, bo1, bo0, m_dark)
                    b.add_quad(bi0, bi1, fi1, fi0, m_dark)
                    b.add_quad(bo0, bo1, bi1, bi0, m_dark)
                else:
                    b.add_quad(fo0, fo1, fi1, fi0, m_face)
                    b.add_quad(bo0, bo1, fo1, fo0, m_dark)
                    b.add_quad(fi0, fi1, bi1, bi0, m_dark)
                    b.add_quad(bi0, bi1, bo1, bo0, m_dark)

        # Gloss-black recessed web at root of twin-spoke slot (just outside lug pocket) & outer barrel seat
        r0, wi0, _, xf0, _, _, _ = spoke_stations[0]
        r1, wi1, _, xf1, _, _, _ = spoke_stations[1]
        b.add_quad(
            to_uv(r0 + 0.006, -wi0, xf0 - 0.011), to_uv(r1, -wi1, xf1 - 0.012),
            to_uv(r1, wi1, xf1 - 0.012),          to_uv(r0 + 0.006, wi0, xf0 - 0.011),
            m_dark,
        )
        rt0, wit0, _, xft0, _, _, _ = spoke_stations[-2]
        rt1, wit1, _, xft1, _, _, _ = spoke_stations[-1]
        b.add_quad(
            to_uv(rt0, -wit0, xft0 - 0.014), to_uv(rt1, -wit1, xft1 - 0.010),
            to_uv(rt1, wit1, xft1 - 0.010),  to_uv(rt0, wit0, xft0 - 0.014),
            m_dark,
        )

    # 7. Valve stem centered cleanly in the wide open window between spoke pairs (180 deg)
    va = math.radians(180.0)
    vu, vv = 0.240 * math.cos(va), 0.240 * math.sin(va)
    rv = 0.0038
    for i in range(10):
        t0, t1 = 2.0 * math.pi * i / 10, 2.0 * math.pi * (i + 1) / 10
        b.add_quad(
            (vu + rv * math.cos(t0), vv + rv * math.sin(t0), x_face_lip - 0.018),
            (vu + rv * math.cos(t1), vv + rv * math.sin(t1), x_face_lip - 0.018),
            (vu + rv * math.cos(t1) * 0.8, vv + rv * math.sin(t1) * 0.8, x_face_lip - 0.005),
            (vu + rv * math.cos(t0) * 0.8, vv + rv * math.sin(t0) * 0.8, x_face_lip - 0.005),
            m_lug,
        )

    # 8. 280 mm Steel Brake Rotor (r = 0.072..0.140 m) visible through the 5 wide open windows
    b.add_revolved_band([
        (0.072, -0.006),
        (0.140, -0.006),
        (0.140, -0.022),
        (0.072, -0.022),
    ], 48, m_rotor)

    return b.build(mesh_name)


if __name__ == '__main__':
    from PIL import Image, ImageDraw

    img = Image.new('RGB', (960, 480), (24, 28, 36))
    dr = ImageDraw.Draw(img)
    for idx, (jb, title) in enumerate(((False, 'Style 431 Bi-Color (026N)'), (True, 'Style 431 Jet Black (026K)'))):
        m = build_style431_rim('preview', 0.0, 0.0, 0.0, 1.0, 0.160, jet_black=jb)
        pts = np.array(m['verts'])
        cols = {
            'bmwi3_w431_rotor': (115, 118, 124),
            'bmwi3_w431_black': (18, 20, 24),
            'bmwi3_w431_jetblack': (32, 35, 42),
            'bmwi3_w431_silver': (218, 224, 232),
            'bmwi3_w431_lug': (165, 170, 178),
            'bmwi3_w428_WheelLogo': (45, 130, 225),
        }
        tris = []
        for mat, tlist in m['groups'].items():
            for t in tlist:
                vs = [pts[v[0]] for v in t]
                mx = sum(p[0] for p in vs) / 3.0
                tris.append((mx, mat, vs))
        tris.sort(key=lambda x: x[0])
        sc = 820.0
        ox = 240 + idx * 480
        for mx, mat, vs in tris:
            poly = [(ox + p[1] * sc, 248 - p[2] * sc) for p in vs]
            dr.polygon(poly, fill=cols.get(mat, (140, 140, 140)))
        dr.text((ox - 90, 10), title, fill=(240, 244, 250))
    # Verify 100% outward-facing geometric winding on silver front faces & center cap for BOTH L (+1) and R (-1)
    for sgn, tag in ((1.0, 'FL'), (-1.0, 'FR')):
        mm = build_style431_rim(f'check_{tag}', sgn * 0.793, -1.285, 0.4608, sgn, 0.1603, jet_black=False)
        pts_c = np.array(mm['verts'])
        nrm_c = np.array(mm['corner_norms'])
        for mat in ('bmwi3_w431_silver', 'bmwi3_w428_WheelLogo', 'bmwi3_w431_lug'):
            bad_geom = bad_nrm = 0
            for t in mm['groups'][mat]:
                v0, v1, v2 = pts_c[t[0][0]], pts_c[t[1][0]], pts_c[t[2][0]]
                gn = np.cross(v1 - v0, v2 - v0)
                if gn[0] * sgn < 0 and mat != 'bmwi3_w431_lug':
                    bad_geom += 1
                an = nrm_c[t[0][2]] + nrm_c[t[1][2]] + nrm_c[t[2][2]]
                if np.dot(gn, an) < 0:
                    bad_nrm += 1
            print(f'  [{tag}] {mat:22s}: {len(mm["groups"][mat]):4d} tris | bad_outward={bad_geom} bad_nrm_sign={bad_nrm}')
            assert bad_geom == 0 and bad_nrm == 0, f'Winding/normal mismatch on {tag} {mat}!'

    out = '/home/stefan/.gemini/antigravity/brain/390ecba5-3018-4108-8f39-d8bfabdd2a57/scratch/style431_preview.png'
    img.save(out)
    print(f'Saved {out}')
