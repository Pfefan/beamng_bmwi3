#!/usr/bin/env python3
"""Generates main.materials.json for all bmwi3_* materials exported into build/art/*.dae."""
import copy, glob, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
ART = os.path.join(ROOT, 'build', 'art')
OUT = sys.argv[1] if len(sys.argv) > 1 else "."

LIGHT_EMISSIVE = {
    'bmwi3_v8_drl_L':   ('bmwi3_v8_drl_L_on',   [0.95, 0.97, 1.0], 6000),
    'bmwi3_v8_drl_R':   ('bmwi3_v8_drl_R_on',   [0.95, 0.97, 1.0], 6000),
    'bmwi3_v8_low':     ('bmwi3_v8_low_on',     [0.96, 0.97, 1.0], 14000),
    'bmwi3_v8_high':    ('bmwi3_v8_high_on',    [1.00, 0.99, 1.0], 28000),
    'bmwi3_v8_tail':    ('bmwi3_v8_tail_on',    [1.00, 0.06, 0.02], 1200),
    'bmwi3_v8_stop':    ('bmwi3_v8_stop_on',    [1.00, 0.04, 0.01], 6500),
    'bmwi3_v8_turn_L':  ('bmwi3_v8_turn_L_on',  [1.00, 0.42, 0.02], 6000),
    'bmwi3_v8_turn_R':  ('bmwi3_v8_turn_R_on',  [1.00, 0.42, 0.02], 6000),
    'bmwi3_v8_reverse': ('bmwi3_v8_reverse_on', [0.96, 0.97, 1.0], 4500),
    'bmwi3_v8_fog':     ('bmwi3_v8_fog_on',     [1.00, 0.04, 0.01], 4500),
}

SW_STAGE0 = {
    'bmwi3_sw_PlasticDkPlain':      {'baseColorFactor': [0.09, 0.09, 0.09, 1], 'roughnessFactor': 0.75},
    'bmwi3_sw_PlasticLogoBlue':     {'baseColorFactor': [0.08, 0.28, 0.62, 1], 'metallicFactor': 0.2, 'roughnessFactor': 0.35},
    'bmwi3_sw_intPlasticLight':     {'baseColorFactor': [0.84, 0.84, 0.82, 1], 'roughnessFactor': 0.45},
    'bmwi3_sw_intPlasticLightBump': {'baseColorFactor': [0.76, 0.76, 0.74, 1], 'roughnessFactor': 0.55},
    'bmwi3_sw_intTexButtons':       {'baseColorMap': '/vehicles/bmwi3/art/textures/bmwi3_sw_interior.jpg', 'roughnessFactor': 0.45},
    'bmwi3_sw_intTexDevices':       {'baseColorMap': '/vehicles/bmwi3/art/textures/bmwi3_sw_interior.jpg', 'roughnessFactor': 0.40},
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


def main():
    base_path = os.path.join(ART, 'base_materials.json')
    if not os.path.exists(base_path):
        raise SystemExit(f'ERROR missing {base_path}; run sh tools/build.sh --reexport first.')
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
        raw = src_defs.get(m)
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
