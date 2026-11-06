#!/usr/bin/env python3
"""Zips a build directory into the mod package (always the same name, overwritten).
Usage: package.py [builddir] [zipfile]   defaults: ../build/generated  ../build/bmwi3_test.zip"""
import sys, os, glob, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'generated')
ZIP = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'build', 'bmwi3_test.zip')
files = sorted(glob.glob(os.path.join(SRC, '*.jbeam')) + glob.glob(os.path.join(SRC, '*.pc')) + glob.glob(os.path.join(SRC, 'info*.json')))
if os.path.join(SRC, 'info.json') not in files: sys.exit('no info.json in build dir (run gen_configs.py)')
with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(f, f'vehicles/bmwi3/{os.path.basename(f)}')
print(ZIP); [print('  vehicles/bmwi3/' + os.path.basename(f)) for f in files]
