#!/bin/sh
# Validate the wired-up build: DAEs parse, all flexbody meshes exist,
# all DAE materials have mapTo entries, zip is up to date.
# Run from the project root (parent of tools/).
set -e
cd "$(dirname "$0")"
[ -x ../.venv/bin/python3 ] && PATH="$(cd ../.venv/bin && pwd):$PATH"
ROOT=$(cd .. && pwd)
python3 "$ROOT/scripts/validate_parts_wiring.py"
python3 "$ROOT/scripts/audit_meshes.py"