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
import re, json, zipfile, os, sys, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from jbeam_common import load as load_jbeam
ART = os.path.join(ROOT, 'build', 'art')
GEN = os.path.join(ROOT, 'build', 'generated')
ZIP = os.path.join(ROOT, 'build', 'bmwi3_test.zip')

errors, warnings = [], []

def err(msg): errors.append(msg); print(f'  ERROR: {msg}')
def warn(msg): warnings.append(msg); print(f'  WARN:  {msg}')

# 1. Auto-discover and parse every DAE in build/art/
daes = {}
dae_files = sorted(glob.glob(os.path.join(ART, '*.dae')))
for req in ('body.dae', 'interior.dae', 'doors.dae', 'wheels.dae', 'steering.dae'):
    if not os.path.exists(os.path.join(ART, req)):
        err(f'{req} missing at {os.path.join(ART, req)}')
for p in dae_files:
    f = os.path.splitext(os.path.basename(p))[0]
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

# 2. All flexbody & prop mesh names across ALL generated JBeam files exist in DAEs
jbeam_files = sorted(glob.glob(os.path.join(GEN, '*.jbeam')))
mesh_names = {m[1] for v in daes.values() for m in v[0]}
flex_meshes, prop_meshes = [], []
BUILTIN_PROPS = {'SPOTLIGHT', 'POINTLIGHT', 'FLARE'}
if jbeam_files:
    for jf in jbeam_files:
        try:
            data = load_jbeam(jf)
        except Exception as e:
            err(f'{os.path.basename(jf)}: JBeam parse failed: {e}')
            continue
        for pn, part in data.items():
            for row in part.get('flexbodies', [])[1:]:
                if isinstance(row, list) and row and isinstance(row[0], str):
                    flex_meshes.append((pn, row[0]))
            for row in part.get('props', [])[1:]:
                if isinstance(row, list) and len(row) > 1 and isinstance(row[1], str) and row[1] not in BUILTIN_PROPS:
                    prop_meshes.append((pn, row[1]))
    missing_flex = [(pn, m) for pn, m in flex_meshes if m not in mesh_names]
    missing_prop = [(pn, m) for pn, m in prop_meshes if m not in mesh_names]
    print()
    print('flexbody meshes across all jbeams:', len(flex_meshes), '| missing from DAEs:', missing_flex or 'NONE')
    for pn, m in missing_flex:
        err(f'{pn}: flexbody mesh "{m}" not in any DAE')
    print('prop meshes across all jbeams:', [m for _, m in prop_meshes], '| missing from DAEs:', missing_prop or 'NONE')
    for pn, m in missing_prop:
        err(f'{pn}: prop mesh "{m}" not in any DAE')
else:
    err('no generated .jbeam files - run build.sh first')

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

# 4. mod zip is up to date and includes every exported DAE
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
    required |= {f'vehicles/bmwi3/art/{f}.dae' for f in daes}
    missing_in_zip = required - set(zi.keys())
    if missing_in_zip:
        for m in sorted(missing_in_zip): err(f'zip missing {m}')
else:
    err('bmwi3_test.zip missing - run build.sh first')

print()
print('=' * 60)
print(f'{"PASS" if not errors else "FAIL"}: {len(errors)} errors, {len(warnings)} warnings')
sys.exit(1 if errors else 0)