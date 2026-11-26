#!/usr/bin/env python3
"""Zips a build directory into the mod package, including art/ files (DAE meshes, textures)."""
import sys, os, glob, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'generated')
ZIP = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'build', 'bmwi3_test.zip')
ART = os.path.join(ROOT, 'build', 'art')
files = sorted(glob.glob(os.path.join(SRC, '*.jbeam')) + glob.glob(os.path.join(SRC, '*.pc')) + glob.glob(os.path.join(SRC, 'info*.json')) + glob.glob(os.path.join(SRC, 'main.materials.json')))
if os.path.join(SRC, 'info.json') not in files: sys.exit('no info.json in build dir')
art_files = []
if os.path.isdir(ART):
    for root_dir, dirs_, fnames in os.walk(ART):
        for fn in fnames:
            if fn.endswith(('.dae', '.json', '.dds', '.png', '.jpg')):
                art_files.append(os.path.join(root_dir, fn))
with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(f, f'vehicles/bmwi3/{os.path.basename(f)}')
    for f in art_files:
        rel = os.path.relpath(f, ART)
        z.write(f, f'vehicles/bmwi3/art/{rel}')
print(ZIP); [print('  vehicles/bmwi3/' + os.path.basename(f)) for f in files]
for f in art_files:
    rel = os.path.relpath(f, ART)
    print(f'  vehicles/bmwi3/art/{rel}')