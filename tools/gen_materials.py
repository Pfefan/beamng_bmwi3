#!/usr/bin/env python3
"""Generates main.materials.json for all bmwi3_* materials exported into build/art/*.dae."""
import copy, glob, json, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
ART = os.path.join(ROOT, 'build', 'art')
OUT = sys.argv[1] if len(sys.argv) > 1 else "."

LIGHT_EMISSIVE = {
    'bmwi3_v8_drl_L':     ('bmwi3_v8_drl_L_on',     [0.95, 0.97, 1.0], 6000),
    'bmwi3_v8_drl_R':     ('bmwi3_v8_drl_R_on',     [0.95, 0.97, 1.0], 6000),
    'bmwi3_v8_low_L':     ('bmwi3_v8_low_L_on',     [0.96, 0.97, 1.0], 14000),
    'bmwi3_v8_low_R':     ('bmwi3_v8_low_R_on',     [0.96, 0.97, 1.0], 14000),
    'bmwi3_v8_high_L':    ('bmwi3_v8_high_L_on',    [1.00, 0.99, 1.0], 28000),
    'bmwi3_v8_high_R':    ('bmwi3_v8_high_R_on',    [1.00, 0.99, 1.0], 28000),
    'bmwi3_v8_tail_L':    ('bmwi3_v8_tail_L_on',    [1.00, 0.06, 0.02], 1200),
    'bmwi3_v8_tail_R':    ('bmwi3_v8_tail_R_on',    [1.00, 0.06, 0.02], 1200),
    'bmwi3_v8_stop_L':    ('bmwi3_v8_stop_L_on',    [1.00, 0.04, 0.01], 6500),
    'bmwi3_v8_stop_R':    ('bmwi3_v8_stop_R_on',    [1.00, 0.04, 0.01], 6500),
    'bmwi3_v8_stop_C':    ('bmwi3_v8_stop_C_on',    [1.00, 0.04, 0.01], 6500),
    'bmwi3_v8_turn_L':    ('bmwi3_v8_turn_L_on',    [1.00, 0.42, 0.02], 6000),
    'bmwi3_v8_turn_R':    ('bmwi3_v8_turn_R_on',    [1.00, 0.42, 0.02], 6000),
    'bmwi3_v8_mturn_L':   ('bmwi3_v8_mturn_L_on',   [1.00, 0.42, 0.02], 6000),
    'bmwi3_v8_mturn_R':   ('bmwi3_v8_mturn_R_on',   [1.00, 0.42, 0.02], 6000),
    'bmwi3_v8_rturn_L':   ('bmwi3_v8_rturn_L_on',   [1.00, 0.42, 0.02], 6000),
    'bmwi3_v8_rturn_R':   ('bmwi3_v8_rturn_R_on',   [1.00, 0.42, 0.02], 6000),
    'bmwi3_v8_reverse_L': ('bmwi3_v8_reverse_L_on', [0.96, 0.97, 1.0], 4500),
    'bmwi3_v8_reverse_R': ('bmwi3_v8_reverse_R_on', [0.96, 0.97, 1.0], 4500),
    'bmwi3_v8_fog_L':     ('bmwi3_v8_fog_L_on',     [1.00, 0.04, 0.01], 4500),
    'bmwi3_v8_fog_R':     ('bmwi3_v8_fog_R_on',     [1.00, 0.04, 0.01], 4500),
}

SPLIT_PARENT = {
    'bmwi3_glass_ws': 'bmwi3_carro_vidros',
    'bmwi3_glass_FL': 'bmwi3_carro_vidros', 'bmwi3_glass_FR': 'bmwi3_carro_vidros',
    'bmwi3_glass_RL': 'bmwi3_carro_vidros', 'bmwi3_glass_RR': 'bmwi3_carro_vidros',
    'bmwi3_glass_QL': 'bmwi3_carro_vidros', 'bmwi3_glass_QR': 'bmwi3_carro_vidros',
    'bmwi3_glass_hatch': 'bmwi3_carro_vidros',
    'bmwi3_lamp_cover_FL': 'bmwi3_v8_lamp_cover', 'bmwi3_lamp_cover_FR': 'bmwi3_v8_lamp_cover',
    'bmwi3_lamp_cover_RL': 'bmwi3_v8_lamp_cover', 'bmwi3_lamp_cover_RR': 'bmwi3_v8_lamp_cover',
    'bmwi3_lamp_cover_BL': 'bmwi3_carro_vidros',  'bmwi3_lamp_cover_BR': 'bmwi3_carro_vidros',
    'bmwi3_v8_low_L': 'bmwi3_v8_low', 'bmwi3_v8_low_R': 'bmwi3_v8_low',
    'bmwi3_v8_high_L': 'bmwi3_v8_high', 'bmwi3_v8_high_R': 'bmwi3_v8_high',
    'bmwi3_v8_tail_L': 'bmwi3_v8_tail', 'bmwi3_v8_tail_R': 'bmwi3_v8_tail',
    'bmwi3_v8_stop_L': 'bmwi3_v8_stop', 'bmwi3_v8_stop_R': 'bmwi3_v8_stop', 'bmwi3_v8_stop_C': 'bmwi3_v8_stop',
    'bmwi3_v8_mturn_L': 'bmwi3_v8_turn_L', 'bmwi3_v8_mturn_R': 'bmwi3_v8_turn_R',
    'bmwi3_v8_rturn_L': 'bmwi3_v8_turn_L', 'bmwi3_v8_rturn_R': 'bmwi3_v8_turn_R',
    'bmwi3_v8_reverse_L': 'bmwi3_v8_reverse', 'bmwi3_v8_reverse_R': 'bmwi3_v8_reverse',
    'bmwi3_v8_fog_L': 'bmwi3_v8_fog', 'bmwi3_v8_fog_R': 'bmwi3_v8_fog',
}

SW_STAGE0 = {
    'bmwi3_sw_PlasticDkPlain':      {'baseColorFactor': [0.09, 0.09, 0.09, 1], 'roughnessFactor': 0.75},
    'bmwi3_sw_PlasticLogoBlue':     {'baseColorFactor': [0.08, 0.28, 0.62, 1], 'metallicFactor': 0.2, 'roughnessFactor': 0.35},
    'bmwi3_sw_intPlasticLight':     {'baseColorFactor': [0.84, 0.84, 0.82, 1], 'roughnessFactor': 0.45},
    'bmwi3_sw_intPlasticLightBump': {'baseColorFactor': [0.76, 0.76, 0.74, 1], 'roughnessFactor': 0.55},
    'bmwi3_sw_intTexButtons':       {'baseColorMap': '/vehicles/bmwi3/art/textures/bmwi3_sw_interior.jpg', 'roughnessFactor': 0.45},
    'bmwi3_sw_intTexDevices':       {'baseColorMap': '/vehicles/bmwi3/art/textures/bmwi3_sw_interior.jpg', 'roughnessFactor': 0.40},
    'bmwi3_hood_liner':             {'baseColorFactor': [0.035, 0.038, 0.042, 1], 'roughnessFactor': 0.72},
    # Authentic BMW Style 428 Bi-Color Y-Turbine rim materials (2014 FBX)
    'bmwi3_w428_WheelAluminumRim':  {'baseColorFactor': [0.84, 0.86, 0.89, 1], 'metallicFactor': 0.88, 'roughnessFactor': 0.20, 'clearCoatFactor': 0.65, 'clearCoatRoughnessFactor': 0.08},
    'bmwi3_w428_WheelPaintDk':      {'baseColorFactor': [0.025, 0.028, 0.033, 1], 'metallicFactor': 0.18, 'roughnessFactor': 0.14, 'clearCoatFactor': 1.0, 'clearCoatRoughnessFactor': 0.05},
    'bmwi3_w428_WheelLogoBlue':     {'baseColorFactor': [0.04, 0.34, 0.78, 1], 'metallicFactor': 0.35, 'roughnessFactor': 0.20, 'clearCoatFactor': 0.9, 'clearCoatRoughnessFactor': 0.06},
    'bmwi3_w428_WheelLogo':         {'baseColorMap': '/vehicles/bmwi3/art/textures/bmwi3_w428_logo.jpg', 'roughnessFactor': 0.22, 'clearCoatFactor': 0.85, 'clearCoatRoughnessFactor': 0.06},
    # True 3D open-spoke BMW Style 431 Bi-Color (026N) & Jet Black (026K) rim materials
    'bmwi3_w431_silver':            {'baseColorFactor': [0.85, 0.87, 0.90, 1], 'metallicFactor': 0.90, 'roughnessFactor': 0.17, 'clearCoatFactor': 0.75, 'clearCoatRoughnessFactor': 0.06},
    'bmwi3_w431_black':             {'baseColorFactor': [0.020, 0.022, 0.026, 1], 'metallicFactor': 0.18, 'roughnessFactor': 0.12, 'clearCoatFactor': 1.0, 'clearCoatRoughnessFactor': 0.04},
    'bmwi3_w431_jetblack':          {'baseColorFactor': [0.030, 0.033, 0.038, 1], 'metallicFactor': 0.32, 'roughnessFactor': 0.14, 'clearCoatFactor': 1.0, 'clearCoatRoughnessFactor': 0.04},
    'bmwi3_w431_rotor':             {'baseColorFactor': [0.42, 0.44, 0.46, 1], 'metallicFactor': 0.85, 'roughnessFactor': 0.36},
    'bmwi3_w431_lug':               {'baseColorFactor': [0.64, 0.66, 0.70, 1], 'metallicFactor': 0.88, 'roughnessFactor': 0.26},
}

DOUBLE_SIDED_MATS = {
    'bmwi3_carro_plastico', 'bmwi3_carro_plastico_1', 'bmwi3_carro_pintura_1',
    'bmwi3_carro_pintura', 'bmwi3_v18_fender_paint', 'bmwi3_v9_rubber',
}


def collect_dae_materials():
    mats = set()
    for dae in sorted(glob.glob(os.path.join(ART, '*.dae'))):
        txt = open(dae).read()
        mats.update(re.findall(r'<material id="[^"]+" name="([^"]+)"', txt))
    return sorted(mats)


def verify_textures(entry, missing_tex):
    for st in entry.get('Stages', []):
        if not isinstance(st, dict):
            continue
        for sk, sv in list(st.items()):
            if isinstance(sv, str) and sv.startswith('@'):
                del st[sk]
            elif isinstance(sv, str) and '/textures/' in sv:
                bn = os.path.basename(sv)
                disk_p = os.path.join(ART, 'textures', bn)
                if not os.path.exists(disk_p):
                    missing_tex.append(bn)


def generate_damage_textures():
    """Generates 1024px glass/lamp damage color+normal maps (opacity controlled cleanly by opacityFactor)."""
    tex_dir = os.path.join(ART, 'textures')
    os.makedirs(tex_dir, exist_ok=True)
    for pat in ('bmwi3_*_dmg*.png', 'bmwi3_*_dmg*.dds'):
        for stale in glob.glob(os.path.join(tex_dir, pat)):
            os.remove(stale)
    sz = 1024

    def height_to_normal(h, strength=4.0):
        gx = np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)
        gy = np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)
        nx, ny, nz = -gx * strength, -gy * strength, np.ones_like(h)
        ln = np.sqrt(nx * nx + ny * ny + nz * nz)
        rgb = np.stack([(nx / ln) * 0.5 + 0.5, (ny / ln) * 0.5 + 0.5, (nz / ln) * 0.5 + 0.5], axis=-1)
        return Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), 'RGB')

    rng = np.random.default_rng(42)

    ws_h = Image.new('L', (sz, sz), 0)
    dr = ImageDraw.Draw(ws_h)
    for cx, cy, rmax, rays in ((340, 410, 440, 28), (710, 560, 340, 22), (240, 740, 240, 14)):
        for k in range(rays):
            ang = 2 * math.pi * k / rays + rng.uniform(-0.07, 0.07)
            x, y = cx, cy
            for step in range(9):
                r = (step + 1) * rmax / 9.0
                ang += rng.uniform(-0.13, 0.13)
                nx, ny = cx + r * math.cos(ang), cy + r * math.sin(ang)
                dr.line([(x, y), (nx, ny)], fill=235 - step * 14, width=2 if step < 2 else 1)
                x, y = nx, ny
        for ring in (34, 72, 124, 190, 270, 360):
            pts = []
            for k in range(rays + 1):
                a = 2 * math.pi * (k % rays) / rays
                rr = ring * rng.uniform(0.86, 1.14)
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            dr.line(pts, fill=190, width=1)
    ws_arr = np.asarray(ws_h.filter(ImageFilter.GaussianBlur(0.5)), dtype=np.float32) / 255.0
    ws_rgb = np.zeros((sz, sz, 3), dtype=np.uint8)
    ws_rgb[..., 0] = np.clip((0.05 + 0.95 * ws_arr) * 255, 0, 255)
    ws_rgb[..., 1] = np.clip((0.065 + 0.935 * ws_arr) * 255, 0, 255)
    ws_rgb[..., 2] = np.clip((0.08 + 0.92 * ws_arr) * 255, 0, 255)
    Image.fromarray(ws_rgb, 'RGB').save(os.path.join(tex_dir, 'bmwi3_ws_dmg_b.color.png'))
    height_to_normal(ws_arr, 7.0).save(os.path.join(tex_dir, 'bmwi3_ws_dmg_nm.normal.png'))
    ws_op = np.clip((0.36 + 0.62 * ws_arr) * 255, 0, 255).astype(np.uint8)
    Image.fromarray(ws_op, 'L').save(os.path.join(tex_dir, 'bmwi3_ws_dmg_o.data.png'))

    sh_h = Image.new('L', (sz, sz), 0)
    dr2 = ImageDraw.Draw(sh_h)
    for _ in range(720):
        x0, y0 = rng.uniform(0, sz), rng.uniform(0, sz)
        a = rng.uniform(0, 2 * math.pi)
        ln = rng.uniform(18, 76)
        dr2.line([(x0, y0), (x0 + ln * math.cos(a), y0 + ln * math.sin(a))], fill=int(rng.integers(170, 255)), width=2)
    sh_arr = np.asarray(sh_h.filter(ImageFilter.GaussianBlur(0.4)), dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:sz, 0:sz]
    ang = np.arctan2(yy - sz * 0.5, xx - sz * 0.5)
    jag = 0.055 * np.sin(11 * ang) + 0.040 * np.cos(17 * ang + 1.1) + 0.030 * np.sin(29 * ang + 0.4)
    edge = np.maximum(np.abs(xx / sz - 0.5), np.abs(yy / sz - 0.5)) * 2.0 + jag
    fringe = np.clip((edge - 0.80) / 0.06, 0.0, 1.0)
    sh_rgb = np.zeros((sz, sz, 3), dtype=np.uint8)
    sh_rgb[..., 0] = np.clip((0.55 + 0.42 * sh_arr) * 255, 0, 255)
    sh_rgb[..., 1] = np.clip((0.60 + 0.38 * sh_arr) * 255, 0, 255)
    sh_rgb[..., 2] = np.clip((0.66 + 0.33 * sh_arr) * 255, 0, 255)
    Image.fromarray(sh_rgb, 'RGB').save(os.path.join(tex_dir, 'bmwi3_shatter_dmg_b.color.png'))
    height_to_normal(sh_arr * fringe, 6.0).save(os.path.join(tex_dir, 'bmwi3_shatter_dmg_nm.normal.png'))
    # Blown-out center (0 opacity) with crisp frosted jagged shard fringe around the frame (like vanilla sbr_glass_dmg)
    sh_op = np.clip(fringe * (0.72 + 0.28 * sh_arr) * 255, 0, 255).astype(np.uint8)
    Image.fromarray(sh_op, 'L').save(os.path.join(tex_dir, 'bmwi3_shatter_dmg_o.data.png'))

    lp_rgb = np.zeros((sz, sz, 3), dtype=np.uint8)
    lp_rgb[..., 0] = np.clip((0.68 + 0.32 * ws_arr) * 255, 0, 255)
    lp_rgb[..., 1] = np.clip((0.72 + 0.28 * ws_arr) * 255, 0, 255)
    lp_rgb[..., 2] = np.clip((0.76 + 0.24 * ws_arr) * 255, 0, 255)
    Image.fromarray(lp_rgb, 'RGB').save(os.path.join(tex_dir, 'bmwi3_lamp_dmg_b.color.png'))

    # Vanilla-style BeamNG PBR PreMulAlpha intact glass maps (matching sbr_glass_b + sbr_glass_o)
    Image.new('RGB', (64, 64), (26, 36, 40)).save(os.path.join(tex_dir, 'bmwi3_glass_front_b.color.png'))
    Image.new('L',   (64, 64), 90).save(os.path.join(tex_dir, 'bmwi3_glass_front_o.data.png'))
    Image.new('RGB', (64, 64), (12, 16, 18)).save(os.path.join(tex_dir, 'bmwi3_glass_rear_b.color.png'))
    Image.new('L',   (64, 64), 148).save(os.path.join(tex_dir, 'bmwi3_glass_rear_o.data.png'))


def main():
    base_path = os.path.join(ART, 'base_materials.json')
    if not os.path.exists(base_path):
        raise SystemExit(f'ERROR missing {base_path}; run sh tools/build.sh --reexport first.')
    generate_damage_textures()
    src_defs = json.load(open(base_path))
    used = collect_dae_materials()
    out = {}
    missing_src = []
    missing_tex = []

    for m in used:
        if m in SW_STAGE0:
            out[m] = {
                'name': m, 'mapTo': m, 'class': 'Material', 'version': 1.5,
                'Stages': [dict(SW_STAGE0[m]), {}, {}, {}],
                'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle',
            }
            continue
        raw = src_defs.get(m) or src_defs.get(SPLIT_PARENT.get(m, ''))
        if raw is None:
            missing_src.append(m)
            out[m] = {
                'name': m, 'mapTo': m, 'class': 'Material', 'version': 1.5,
                'Stages': [{'baseColorFactor': [0.25, 0.25, 0.25, 1], 'roughnessFactor': 0.5}, {}, {}, {}],
                'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle',
            }
            continue
        entry = copy.deepcopy(raw)
        entry['name'] = m
        entry['mapTo'] = m
        entry['version'] = 1.5
        verify_textures(entry, missing_tex)
        if m in ('bmwi3_carro_pintura', 'bmwi3_v18_fender_paint'):
            entry['Stages'][0] = {
                'baseColorFactor': [1.0, 1.0, 1.0, 1.0],
                'colorPaletteMap': '/vehicles/common/nullcolormaskR.color.png',
                'clearCoatFactor': 1.0,
                'metallicFactor': 1.0,
                'roughnessFactor': 1.0,
            }
        if m in DOUBLE_SIDED_MATS:
            entry['doubleSided'] = True
        # Polish OEM piano-black clearcoat & machined silver faces on Styles 429 & 430
        if m.startswith(('bmwi3_wheel25_black_429_', 'bmwi3_wheel25_pocket_429_',
                         'bmwi3_wheel25_black_430_', 'bmwi3_wheel25_pocket_430_')):
            st0 = entry['Stages'][0]
            st0['baseColorFactor'] = [0.016, 0.018, 0.022, 1]
            st0['metallicFactor'] = 0.20
            st0['roughnessFactor'] = 0.12
            st0['clearCoatFactor'] = 1.0
            st0['clearCoatRoughnessFactor'] = 0.04
        elif m.startswith(('bmwi3_wheel25_silver_429_', 'bmwi3_wheel25_silver_430_')):
            st0 = entry['Stages'][0]
            st0['metallicFactor'] = 0.86
            st0['roughnessFactor'] = 0.19
            st0['clearCoatFactor'] = 0.65
            st0['clearCoatRoughnessFactor'] = 0.07
        # Intact automotive glass: exact vanilla BeamNG PreMulAlpha PBR format (baseColorMap + opacityMap,
        # matching sbr_glass) with doubleSided + invertBackFaceNormals so panes render crisply inside & out.
        if m in ('bmwi3_glass_ws', 'bmwi3_glass_FL', 'bmwi3_glass_FR',
                 'bmwi3_glass_RL', 'bmwi3_glass_RR', 'bmwi3_glass_QL', 'bmwi3_glass_QR', 'bmwi3_glass_hatch'):
            tier = 'front' if m in ('bmwi3_glass_ws', 'bmwi3_glass_FL', 'bmwi3_glass_FR') else 'rear'
            entry['alphaRef'] = 0
            entry['doubleSided'] = True
            entry['invertBackFaceNormals'] = True
            entry['translucent'] = True
            entry['translucentBlendOp'] = 'PreMulAlpha'
            entry['translucentRecvShadows'] = True
            entry['castShadows'] = False
            entry['dynamicCubemap'] = True
            entry['Stages'][0] = {
                'baseColorMap': f'/vehicles/bmwi3/art/textures/bmwi3_glass_{tier}_b.color.png',
                'opacityMap': f'/vehicles/bmwi3/art/textures/bmwi3_glass_{tier}_o.data.png',
                'metallicFactor': 0.72,
                'roughnessFactor': 0.0,
                'pixelSpecular': True,
            }
        out[m] = entry

    used_set = set(used)
    for k in sorted(src_defs):
        if ('.skin_interior.' in k or '.skin_bmwi3_wood.' in k) and k.split('.skin_')[0] in used_set and k not in out:
            entry = copy.deepcopy(src_defs[k])
            entry['name'] = k
            entry['mapTo'] = k
            entry['version'] = 1.5
            verify_textures(entry, missing_tex)
            out[k] = entry

    for world in ('i3_deka', 'i3_tera'):
        for base_m, col in (('bmwi3_sw_intPlasticLight', [0.16, 0.16, 0.17, 1]),
                            ('bmwi3_sw_intPlasticLightBump', [0.13, 0.13, 0.14, 1])):
            sk = f'{base_m}.skin_interior.{world}'
            out[sk] = {
                'name': sk, 'mapTo': sk, 'class': 'Material', 'version': 1.5,
                'Stages': [{'baseColorFactor': col, 'roughnessFactor': 0.5}, {}, {}, {}],
                'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle',
            }

    for base_m, (on_name, rgb, nits) in LIGHT_EMISSIVE.items():
        if base_m not in out:
            continue
        on_entry = copy.deepcopy(out[base_m])
        on_entry['name'] = on_name
        on_entry['mapTo'] = on_name
        st0 = on_entry['Stages'][0]
        st0['baseColorFactor'] = [rgb[0], rgb[1], rgb[2], 1]
        st0['emissiveFactor'] = rgb
        st0['emissiveIntensityNits'] = nits
        st0['roughnessFactor'] = 0.12
        out[on_name] = on_entry

    # Damaged glass & lamp lens swap materials using vanilla BeamNG PreMulAlpha + opacityMap
    out['bmwi3_windscreen_dmg'] = {
        'name': 'bmwi3_windscreen_dmg', 'mapTo': 'bmwi3_windscreen_dmg', 'class': 'Material', 'version': 1.5,
        'translucent': True, 'translucentBlendOp': 'PreMulAlpha', 'translucentRecvShadows': True,
        'alphaTest': False, 'alphaRef': 0, 'castShadows': False, 'doubleSided': True, 'invertBackFaceNormals': True,
        'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle',
        'Stages': [{
            'baseColorMap': '/vehicles/bmwi3/art/textures/bmwi3_ws_dmg_b.color.png',
            'normalMap': '/vehicles/bmwi3/art/textures/bmwi3_ws_dmg_nm.normal.png',
            'opacityMap': '/vehicles/bmwi3/art/textures/bmwi3_ws_dmg_o.data.png',
            'metallicFactor': 0.72, 'roughnessFactor': 0.04, 'pixelSpecular': True,
        }, {}, {}, {}],
    }
    out['bmwi3_glass_dmg'] = {
        'name': 'bmwi3_glass_dmg', 'mapTo': 'bmwi3_glass_dmg', 'class': 'Material', 'version': 1.5,
        'translucent': True, 'translucentBlendOp': 'PreMulAlpha', 'translucentRecvShadows': True,
        'alphaTest': False, 'alphaRef': 0, 'castShadows': False, 'doubleSided': True, 'invertBackFaceNormals': True,
        'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle',
        'Stages': [{
            'baseColorMap': '/vehicles/bmwi3/art/textures/bmwi3_shatter_dmg_b.color.png',
            'normalMap': '/vehicles/bmwi3/art/textures/bmwi3_shatter_dmg_nm.normal.png',
            'opacityMap': '/vehicles/bmwi3/art/textures/bmwi3_shatter_dmg_o.data.png',
            'metallicFactor': 0.72, 'roughnessFactor': 0.06, 'pixelSpecular': True,
        }, {}, {}, {}],
    }
    out['bmwi3_lamp_dmg'] = {
        'name': 'bmwi3_lamp_dmg', 'mapTo': 'bmwi3_lamp_dmg', 'class': 'Material', 'version': 1.5,
        'translucent': True, 'translucentBlendOp': 'PreMulAlpha', 'translucentRecvShadows': True,
        'alphaTest': False, 'alphaRef': 0, 'castShadows': False, 'doubleSided': True, 'invertBackFaceNormals': True,
        'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle',
        'Stages': [{
            'baseColorMap': '/vehicles/bmwi3/art/textures/bmwi3_lamp_dmg_b.color.png',
            'normalMap': '/vehicles/bmwi3/art/textures/bmwi3_ws_dmg_nm.normal.png',
            'opacityMap': '',
            'metallicFactor': 0.06, 'roughnessFactor': 0.08, 'opacityFactor': 0.16,
        }, {}, {}, {}],
    }

    # Live HTML cockpit screens (driver cluster 0..4/9 U, center iDrive 4/9..1 U)
    for scr_mat in ('bmwi3_v8_cluster', 'bmwi3_cabin_screen'):
        if scr_mat in out:
            out[scr_mat] = {
                'name': scr_mat, 'mapTo': scr_mat, 'class': 'Material', 'version': 1.5,
                'doubleSided': True, 'castShadows': False, 'dynamicCubemap': True,
                'materialTag0': 'beamng', 'materialTag1': 'vehicle',
                'Stages': [{
                    'baseColorFactor': [0.02, 0.02, 0.02, 1],
                    'metallicFactor': 0.10,
                    'roughnessFactor': 0.14,
                    'emissive': True,
                    'emissiveFactor': [1, 1, 1],
                    'emissiveMap': '@bmwi3_screens',
                    'emissiveIntensityNits': 0.9,
                    'emissiveIgnoreExposure': True,
                }, {}, {}, {}],
            }

    out['defaultmaterial'] = {
        'name': 'defaultmaterial', 'mapTo': 'defaultmaterial', 'class': 'Material', 'version': 1.5,
        'Stages': [{'baseColorFactor': [0.2, 0.2, 0.2, 1], 'roughnessFactor': 0.5}, {}, {}, {}],
        'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle',
    }

    if missing_src:
        print('WARN missing source materials:', missing_src)
    if missing_tex:
        raise SystemExit(f'ERROR missing texture files in build/art/textures: {sorted(set(missing_tex))}')

    with open(os.path.join(OUT, 'main.materials.json'), 'w') as f:
        json.dump(out, f, indent=2)
    print(f'Generated main.materials.json with {len(out)} bmwi3_* materials ({len(LIGHT_EMISSIVE)} emissive light states).')


if __name__ == '__main__':
    main()
