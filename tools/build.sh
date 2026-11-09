#!/bin/sh
# Full build: regenerate JBeam + configs into build/generated (wiped first, so removed configs cannot leak into the zip),
# validate the default chain and every .pc config, then write build/bmwi3_test.zip (same name every time).
# Order matters: suspension (writes mass_budget.json) -> drivetrain (adds its masses) -> interior (adds its masses)
# -> chassis (solves lattice weights) -> configs -> validate.
set -e
cd "$(dirname "$0")"
[ -x ../.venv/bin/python3 ] && PATH="$(cd ../.venv/bin && pwd):$PATH"
O=../build/generated
rm -rf "$O"; mkdir -p "$O"
J="$O/bmwi3_chassis.jbeam $O/bmwi3_suspension_F.jbeam $O/bmwi3_suspension_R.jbeam $O/bmwi3_drivetrain.jbeam $O/bmwi3_interior.jbeam"
python3 gen_suspension.py "$O" > "$O/kinematics_report.txt"
python3 gen_drivetrain.py "$O" > "$O/drivetrain_report.txt"
python3 gen_interior.py "$O" > "$O/interior_report.txt"
python3 gen_chassis.py "$O/bmwi3_chassis.jbeam"
python3 gen_configs.py "$O" > /dev/null
python3 validate_jbeam.py $J
for pc in "$O"/*.pc; do
  r="$O/validate_$(basename "$pc" .pc).txt"
  python3 validate_jbeam.py --pc "$pc" $J > "$r" || { cat "$r"; echo "config $pc FAILED"; exit 1; }
  echo "$(basename "$pc"): $(tail -1 "$r"), $(grep -c '^WARN' "$r") warnings"
done
python3 package.py "$O" ../build/bmwi3_test.zip