BMW i3 BeamNG project (session 11)
STATUS: WORKING PROTOTYPE. Session 10 added rear subframe + transaxle node (rtra) so the rear torque-reaction
triangle spans 3 rigid structures (transaxle, diff, chassis) matching eSBR topology. Session 11 user test
confirms: car spawns stable, holds shape, IS DRIVABLE. This is the working-prototype base.
Read docs/BUILD_STATE.md first; see "Roadmap" section there for next steps to make it an actual usable mod.

Layout (only sources are tracked in git; everything under build/ is regenerated and git-ignored)
  tools/   generators, validator, drop_test.py, gen_configs.py (test configs), package.py, build.sh
  docs/    BUILD_STATE (read first), IMPLEMENTATION_NOTES, TEST_RESULTS
  build/generated/     generated JBeam, .pc/info files, reports, per-config validator output (wiped on every build)
  build/bmwi3_test.zip the mod package, ALWAYS this name, overwritten on every build

Install: keep exactly one bmwi3 zip in the BeamNG mods folder: bmwi3_test.zip (replace it on every new build).
The in-game config name ends with a build ID like [xxxxxxx] (hash of the jbeam files) to show which build is loaded.
Default config is "Torque reaction fixed (v10)" -- the working-prototype base.

Setup (once): python3 -m venv .venv && .venv/bin/pip install numpy scipy
Build:        sh tools/build.sh      (generate -> validate default chain + every .pc -> build/bmwi3_test.zip)
Drop test:    cd tools && RAMP=0.0001 ../.venv/bin/python drop_test.py --pc ../build/generated/bmwi3_torquefix.pc ../build/generated/bmwi3_chassis.jbeam,../build/generated/bmwi3_suspension_F.jbeam,../build/generated/bmwi3_suspension_R.jbeam,../build/generated/bmwi3_drivetrain.jbeam 3.0
Steering sign: if reversed in game set STEER_SIGN = -1 in tools/gen_suspension.py and rebuild.
Reference inputs (git-ignored, not redistributable): sbr.zip (eSBR, SAMPLE_REFERENCE), 2014_BMW_i3.zip (visual donor).