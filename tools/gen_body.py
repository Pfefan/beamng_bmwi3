#!/usr/bin/env python3
"""Generates bmwi3_body.jbeam: flexbody bindings for ALL visual parts.

Session 13 (full parts import): the FBX actually contains 20 separate part meshes
(the old 'wheels are baked into the body' assumption was wrong - it came from a
buggy FBX parser that only saw 1 of 20 geometries). All parts exported at their
true positions (calibrated to the physics spawn pose, DZ = +0.1014) by
scripts/export_i3_parts.py:

  art/body.dae      body, headlights, taillights, undercarriage
  art/interior.dae  interior, dash, seats
  art/doors.dae     doorFL, doorFR, doorRL, doorRR
  art/wheels.dae    i3_wheel_{FL,FR,RL,RR} (rim+disc), i3_tire_* (tread),
                    caliper{FL,FR,RL,RR} (separate FBX brake parts)
  art/steering.dae  i3_steer (bound in bmwi3_interior.jbeam as a steering prop)

Binding rules (BeamNG flexbody docs):
  * mesh renders at its DAE pose and follows the MOVEMENT of the bound nodes,
    so every mesh is authored exactly where its nodes spawn.
  * wheels: single-block pressureWheels create node groups wheel_XX (hub ring,
    spins with the wheel) and tire_XX (tire rings) - rim meshes bind to the hub
    group, tire meshes to the tire group so they roll/deform with the physics.
  * calipers must NOT spin -> bound to the knuckle groups (bmwi3_hub_F/R).
  * body bound to chassis only (suspension groups removed: their nodes move
    relative to the shell and would deform the arches).
"""
import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "."

L = []; w = L.append
w('{')

# ---- Body group (exterior shell + lights + underbody)
w('"bmwi3_body": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 body (all 20 FBX parts)","value":2000},')
w('    "slotType":"bmwi3_body",')
w('    // All meshes exported from 2014_BMW_i3_LOW.fbx at true positions (spawn-pose calibrated).')
w('    "flexbodies":[')
w('        ["mesh", "[group]:"],')
w('        // exterior shell + lights + underbody -> body structure')
w('        ["body", ["bmwi3_chassis"]],')
w('        ["headlights", ["bmwi3_chassis"]],')
w('        ["taillights", ["bmwi3_chassis"]],')
w('        ["undercarriage", ["bmwi3_chassis","bmwi3_battery"]],')
w('        // doors (static for now - hinge nodes are a future jbeam phase)')
w('        ["doorFL", ["bmwi3_chassis"]],')
w('        ["doorFR", ["bmwi3_chassis"]],')
w('        ["doorRL", ["bmwi3_chassis"]],')
w('        ["doorRR", ["bmwi3_chassis"]],')
w('        // brake calipers -> knuckle groups (follow steering, do not spin)')
w('        ["caliperFL", ["bmwi3_hub_F"]],')
w('        ["caliperFR", ["bmwi3_hub_F"]],')
w('        ["caliperRL", ["bmwi3_hub_R"]],')
w('        ["caliperRR", ["bmwi3_hub_R"]],')
w('        // wheel rims -> pressureWheel hub groups (spin with the wheel)')
w('        ["i3_wheel_FL", ["wheel_FL"]],')
w('        ["i3_wheel_FR", ["wheel_FR"]],')
w('        ["i3_wheel_RL", ["wheel_RL"]],')
w('        ["i3_wheel_RR", ["wheel_RR"]],')
w('        // tires -> pressureWheel hub+tire groups (matches vanilla binding so sidewall anchors cleanly to the rim)')
w('        ["i3_tire_FL", ["wheel_FL","tire_FL"]],')
w('        ["i3_tire_FR", ["wheel_FR","tire_FR"]],')
w('        ["i3_tire_RL", ["wheel_RL","tire_RL"]],')
w('        ["i3_tire_RR", ["wheel_RR","tire_RR"]],')
w('    ],')
w('},')

# ---- Interior mesh group (cabin trim + dash + seats)
w('"bmwi3_interior_mesh": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 interior (trim, dash, seats)","value":500},')
w('    "slotType":"bmwi3_interior_mesh",')
w('    // interior trim + dashboard + seats at their true FBX positions (+DZ calibration).')
w('    "flexbodies":[')
w('        ["mesh", "[group]:"],')
w('        ["interior", ["bmwi3_chassis","bmwi3_dash","bmwi3_steering_column"]],')
w('        ["dash", ["bmwi3_dash","bmwi3_chassis"]],')
w('        ["seats", ["bmwi3_chassis"]],')
w('    ],')
w('},')

w('}')
open(f"{OUT}/bmwi3_body.jbeam",'w').write("\n".join(L)+"\n")
print("Generated bmwi3_body.jbeam: 16 exterior/wheel flexbodies + 3 interior flexbodies "
      "(body, headlights, taillights, undercarriage, 4 doors, 4 calipers, 4 rims, 4 tires, interior, dash, seats).")