#!/bin/sh
# Re-extract DAE meshes from the FBX model into build/art/, and copy the 8
# texture JPGs from the FBX source folder to build/art/ (where the materials
# json expects them).
#
# Run from anywhere: sh tools/export.sh
# The FBX is auto-discovered by export_i3_parts.py — no env var, no copy needed
# as long as the FBX is in one of the standard locations (see the docstring
# at the top of scripts/export_i3_parts.py).
set -e
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$SCRIPT_DIR/.." && pwd)
[ -x "$ROOT/.venv/bin/python3" ] && PATH="$ROOT/.venv/bin:$PATH"

mkdir -p "$ROOT/build/art"

# 1. Export DAEs from the FBX (auto-discovered).
python3 "$ROOT/scripts/export_i3_parts.py"

# 2. Copy the 8 texture JPGs from the FBX source folder to build/art/.
# Look in the same candidate locations as the Python script.
FBX_DIR=""
for p in "$ROOT/assets/2014_BMW_i3/2014_BMW_i3_FBX" \
         "$ROOT/2014_BMW_i3/2014_BMW_i3_FBX" \
         "$ROOT/assets"; do
    if [ -d "$p" ] && ls "$p"/*.fbx >/dev/null 2>&1; then
        FBX_DIR="$p"; break
    fi
done
if [ -n "$FBX_DIR" ]; then
    cp -u "$FBX_DIR"/*.jpg "$ROOT/build/art/" 2>/dev/null || true
    echo "Textures copied from $FBX_DIR to build/art/"
else
    echo "WARNING: could not find a folder with .fbx + .jpg files to copy textures from." >&2
    echo "         Manually copy the 8 .jpg files from the FBX download into build/art/" >&2
fi

echo
echo "DAEs and textures written to $ROOT/build/art/"
echo "Now run: sh tools/build.sh"