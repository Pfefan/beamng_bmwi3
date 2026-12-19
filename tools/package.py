#!/usr/bin/env python3
"""Zips a build directory into the mod package, including art/ files (DAE meshes, textures)."""
import sys, os, glob, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'generated')
ZIP = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'build', 'bmwi3_test.zip')
ART = os.path.join(ROOT, 'build', 'art')
LUA = os.path.join(ROOT, 'tools', 'lua')
GAUGES = os.path.join(ROOT, 'tools', 'gauges_screen')
INPUT_ACTIONS = os.path.join(ROOT, 'tools', 'input_actions.json')
INPUTMAPS = os.path.join(ROOT, 'tools', 'inputmaps')
files = sorted(glob.glob(os.path.join(SRC, '*.jbeam')) + glob.glob(os.path.join(SRC, '*.pc')) + glob.glob(os.path.join(SRC, 'info*.json')) + glob.glob(os.path.join(SRC, 'main.materials.json')))
if os.path.join(SRC, 'info.json') not in files: sys.exit('no info.json in build dir')
art_files = []
if os.path.isdir(ART):
    for root_dir, dirs_, fnames in os.walk(ART):
        for fn in fnames:
            if fn.endswith(('.dae', '.json', '.dds', '.png', '.jpg')) and fn != 'base_materials.json':
                art_files.append(os.path.join(root_dir, fn))
lua_files = []
include_debug = os.environ.get('BMWI3_DEBUG_LUA', '1') != '0'
if os.path.isdir(LUA):
    for root_dir, dirs_, fnames in os.walk(LUA):
        for fn in fnames:
            if fn.endswith('.lua') and (include_debug or fn != 'bmwi3_debug.lua'):
                lua_files.append(os.path.join(root_dir, fn))
gauge_files = []
if os.path.isdir(GAUGES):
    for root_dir, dirs_, fnames in os.walk(GAUGES):
        for fn in fnames:
            if fn.endswith(('.html', '.css', '.js', '.svg', '.png')):
                gauge_files.append(os.path.join(root_dir, fn))
with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(f, f'vehicles/bmwi3/{os.path.basename(f)}')
    for f in art_files:
        rel = os.path.relpath(f, ART)
        z.write(f, f'vehicles/bmwi3/art/{rel}')
    for f in lua_files:
        rel = os.path.relpath(f, LUA)
        z.write(f, f'vehicles/bmwi3/lua/{rel}')
    for f in gauge_files:
        rel = os.path.relpath(f, GAUGES)
        z.write(f, f'vehicles/bmwi3/gauges_screen/{rel}')
    if os.path.isfile(INPUT_ACTIONS):
        z.write(INPUT_ACTIONS, f'vehicles/bmwi3/{os.path.basename(INPUT_ACTIONS)}')
    if os.path.isdir(INPUTMAPS):
        for fn in sorted(os.listdir(INPUTMAPS)):
            if fn.endswith('.json'):
                z.write(os.path.join(INPUTMAPS, fn), f'vehicles/bmwi3/inputmaps/{fn}')
print(ZIP); [print('  vehicles/bmwi3/' + os.path.basename(f)) for f in files]
for f in art_files:
    rel = os.path.relpath(f, ART)
    print(f'  vehicles/bmwi3/art/{rel}')
for f in lua_files:
    rel = os.path.relpath(f, LUA)
    print(f'  vehicles/bmwi3/lua/{rel}')
for f in gauge_files:
    rel = os.path.relpath(f, GAUGES)
    print(f'  vehicles/bmwi3/gauges_screen/{rel}')