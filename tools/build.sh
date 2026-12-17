#!/bin/sh
# Full local build: regenerate DAE meshes from the FBX (if missing or if
# export.sh is run first), generate JBeam + configs into build/generated,
# validate the default chain + every .pc config, write build/bmwi3_test.zip.
#
# Usage:
#   sh tools/build.sh            # build only (uses existing build/art/*.dae)
#   sh tools/export.sh           # re-extract DAEs from the FBX (run after FBX change)
#   sh tools/build.sh --reexport # export then build in one step
set -e
cd "$(dirname "$0")"
[ -x ../.venv/bin/python3 ] && PATH="$(cd .. && pwd)/.venv/bin:$PATH"
ROOT=$(cd .. && pwd)
O=$ROOT/build/generated
ART=$ROOT/build/art
mkdir -p "$O" "$ART"

# Optional one-shot re-export of DAEs and textures.
if [ "$1" = "--reexport" ]; then
    EXPORTER="$ROOT/scripts/export_meshes.local.py"
    [ -f "$EXPORTER" ] || EXPORTER="$ROOT/scripts/export_i3_parts.py"
    python3 "$EXPORTER" || {
        echo "ERROR: mesh export failed." >&2
        exit 1
    }
fi

if ! ls "$ART"/*.dae >/dev/null 2>&1; then
    echo "WARNING: no .dae files in $ART. Run 'sh tools/build.sh --reexport' first." >&2
fi
if ! ls "$ART"/textures/*.png >/dev/null 2>&1; then
    echo "WARNING: no textures in $ART/textures. Run 'sh tools/build.sh --reexport' first." >&2
fi

rm -rf "$O"; mkdir -p "$O"
J="$O/bmwi3_chassis.jbeam $O/bmwi3_suspension_F.jbeam $O/bmwi3_suspension_R.jbeam $O/bmwi3_drivetrain.jbeam $O/bmwi3_interior.jbeam $O/bmwi3_doors.jbeam $O/bmwi3_tailgate.jbeam $O/bmwi3_hood.jbeam $O/bmwi3_panels.jbeam $O/bmwi3_dse.jbeam $O/bmwi3_body.jbeam"
python3 gen_suspension.py "$O" > "$O/kinematics_report.txt"
python3 gen_drivetrain.py "$O" > "$O/drivetrain_report.txt"
python3 gen_interior.py "$O" > "$O/interior_report.txt"
python3 gen_doors.py "$O" > "$O/doors_report.txt"
python3 gen_tailgate.py "$O" > "$O/tailgate_report.txt"
python3 gen_hood.py "$O" > "$O/hood_report.txt"
python3 gen_panels.py "$O" > "$O/panels_report.txt"
python3 gen_dse.py "$O" > "$O/dse_report.txt"
python3 gen_chassis.py "$O/bmwi3_chassis.jbeam"
python3 gen_body.py "$O" > "$O/body_report.txt"
python3 gen_materials.py "$O" > "$O/materials_report.txt"
python3 gen_configs.py "$O" > /dev/null
python3 validate_jbeam.py $J
for pc in "$O"/*.pc; do
    r="$O/validate_$(basename "$pc" .pc).txt"
    python3 validate_jbeam.py --pc "$pc" $J > "$r" || { cat "$r"; echo "config $pc FAILED"; exit 1; }
    echo "$(basename "$pc"): $(tail -1 "$r"), $(grep -c '^WARN' "$r") warnings"
done
# offline physics gates (fail-fast: never pipe exit codes away, never package a failing build)
run_gate() {
    name=$1; log=$2; lines=$3; shift 3
    if "$@" > "$log"; then
        tail -n "$lines" "$log"
    else
        cat "$log" >&2
        echo "ERROR: offline physics gate '$name' FAILED — aborting before packaging." >&2
        exit 1
    fi
}
run_gate drop "$O/sim_drop.txt" 4 python3 physics_sim.py drop $J
run_gate closures "$O/sim_closures.txt" 14 python3 physics_sim.py closures $J
run_gate crash "$O/sim_crash.txt" 7 python3 physics_sim.py crash --speed 50 --max-restitution 0.35 --max-cell-strain 0.05 $J
pc_count=$(ls "$O"/*.pc 2>/dev/null | wc -l)
if [ "$pc_count" -gt 1 ]; then
    for pc in "$O"/*.pc; do
        base=$(basename "$pc" .pc)
        run_gate "drop:$base" "$O/sim_drop_$base.txt" 3 python3 physics_sim.py drop --pc "$pc" $J
    done
fi
python3 package.py "$O" "$ROOT/build/bmwi3_test.zip"