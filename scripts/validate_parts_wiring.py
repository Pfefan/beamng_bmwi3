#!/usr/bin/env python3
"""Validate the exported DAEs + jbeam + materials wiring.

Run from the project root: python3 scripts/validate_parts_wiring.py
(or: sh tools/validate.sh which is a thin wrapper).

Checks (all must pass for the mod to load cleanly in BeamNG):
  1. Every DAE in build/art/ parses as valid XML.
  2. Every flexbody mesh name in bmwi3_body.jbeam has a matching
     <geometry name="..."> in one of the DAE files.
  3. Every DAE material name has a matching "mapTo" entry in
     main.materials.json (otherwise BeamNG logs [NO-MATERIAL]).
  4. The steering prop mesh name in bmwi3_interior.jbeam exists in a DAE.
  5. The mod zip build/bmwi3_test.zip exists and contains the expected
     vehicles/bmwi3/... files.
"""
import xml.dom.minidom as md
import re, json, zipfile, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
ART = os.path.join(ROOT, 'build', 'art')
GEN = os.path.join(ROOT, 'build', 'generated')
ZIP = os.path.join(ROOT, 'build', 'bmwi3_test.zip')

errors, warnings = [], []

def err(msg): errors.append(msg); print(f'  ERROR: {msg}')
def warn(msg): warnings.append(msg); print(f'  WARN:  {msg}')

# 1. DAEs parse and gather mesh + material names
daes = {}
for f in ['body', 'interior', 'doors', 'wheels', 'steering']:
    p = os.path.join(ART, f + '.dae')
    if not os.path.exists(p):
        err(f'{f}.dae missing at {p}')
        continue
    try:
        d = open(p).read()
        md.parseString(d)
    except Exception as e:
        err(f'{f}.dae XML parse failed: {e}')
        continue
    meshes = re.findall(r'<geometry id="([^"]+)" name="([^"]+)"', d)
    mats = sorted(set(re.findall(r'<material id="[^"]+" name="([^"]+)"', d)))
    daes[f] = (meshes, mats)
    print(f'{f}.dae: meshes={[m[1] for m in meshes]}')
    print(f'   materials: {mats}')

# 2. flexbody mesh names exist in DAEs
body_jb_path = os.path.join(GEN, 'bmwi3_body.jbeam')
if os.path.exists(body_jb_path):
    jb = open(body_jb_path).read()
    mesh_names = {m[1] for v in daes.values() for m in v[0]}
    flex = re.findall(r'\["([a-zA-Z0-9_]+)", \["', jb)
    missing = [m for m in flex if m not in mesh_names and m != 'mesh']
    print()
    print('flexbody meshes in jbeam:', len(flex), '| missing from DAEs:', missing or 'NONE')
    if missing:
        for m in missing: err(f'flexbody mesh "{m}" not in any DAE')
else:
    err('bmwi3_body.jbeam missing - run build.sh first')

# 3. DAE materials have mapTo entries in main.materials.json
mj_path = os.path.join(GEN, 'main.materials.json')
if os.path.exists(mj_path) and daes:
    mj = json.load(open(mj_path))
    mapto = {v['mapTo'] for v in mj.values()}
    all_dae_mats = {m for v in daes.values() for m in v[1]}
    unmapped = all_dae_mats - mapto
    print('DAE materials:', len(all_dae_mats), '| without mapTo entry:', sorted(unmapped) or 'NONE')
    if unmapped:
        for m in sorted(unmapped): warn(f'material "{m}" has no mapTo entry (BeamNG will log [NO-MATERIAL])')
elif daes:
    err('main.materials.json missing - run build.sh first')

# 4. steering prop mesh exists
interior_jb_path = os.path.join(GEN, 'bmwi3_interior.jbeam')
if os.path.exists(interior_jb_path):
    interior_jb = open(interior_jb_path).read()
    prop_mesh = re.findall(r'\["steering","([^"]+)"', interior_jb)
    present = prop_mesh[0] in {m[1] for v in daes.values() for m in v[0]} if prop_mesh else False
    print('steering prop mesh:', prop_mesh, '| present in DAEs:', present)
    if prop_mesh and not present:
        err(f'steering prop mesh "{prop_mesh[0]}" not in any DAE')

# 5. mod zip is up to date
if os.path.exists(ZIP):
    z = zipfile.ZipFile(ZIP)
    zi = {i.filename: i.file_size for i in z.infolist()}
    total = sum(zi.values()) / 1e6
    zsize = os.path.getsize(ZIP) / 1e6
    print()
    print(f'zip entries: {len(zi)} | uncompressed {total:.1f} MB | zip {zsize:.1f} MB')
    for n in sorted(zi):
        print(f'  {zi[n]/1e6:7.2f} MB  {n}')
    required = {'vehicles/bmwi3/info.json', 'vehicles/bmwi3/main.materials.json',
                'vehicles/bmwi3/bmwi3_chassis.jbeam', 'vehicles/bmwi3/bmwi3_torquefix.pc'}
    missing_in_zip = required - set(zi.keys())
    if missing_in_zip:
        for m in sorted(missing_in_zip): err(f'zip missing {m}')
else:
    err('bmwi3_test.zip missing - run build.sh first')

print()
print('=' * 60)
print(f'{"PASS" if not errors else "FAIL"}: {len(errors)} errors, {len(warnings)} warnings')
sys.exit(1 if errors else 0)