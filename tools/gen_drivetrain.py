#!/usr/bin/env python3
"""Generates bmwi3_drivetrain.jbeam: rear electric motor, open rear differential, 9.665:1 final drive, halfshaft shafts,
battery pack (energyStorage mainBattery). Run after gen_suspension.py (adds its masses to mass_budget.json) and before gen_chassis.py.
Evidence labels: electricMotor/differential/shaft keys = SAMPLE_REFERENCE (eSBR) + forum corroboration, NOT official DOCS pages;
energyStorage/electricBattery keys = DOCS (energystorage page); vehicleController electricMotor keys = DOCS (shift logic page).
All numbers ESTIMATE. Not tested in BeamNG."""
import sys, json, math
import numpy as np
from bmwi3_params import *
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
MOTOR_NODE_KG, RDIFF_KG = 7.0, 12.0          # ESTIMATE: motor+inverter+gear ~68 kg (real i3 value UNKNOWN)
BATT_KG = 280.0                              # ESTIMATE: 42.2 kWh gross pack (real mass UNKNOWN)
GEAR = 9.665                                 # project target reduction ratio
MAXRPM = 11000                               # ~150.2 km/h at 0.3498 m radius and 9.665:1 (ESTIMATE)
torque = [[0,250],[1000,250],[2000,250],[3000,250],[4000,250],[4775,250],[5000,239],[6000,199],[7000,171],[8000,149],
          [9000,133],[10000,119],[11000,109],[12000,100]]    # ESTIMATE: 250 Nm flat to 4775 rpm, then 125 kW constant power
yd = (Y_R)                                    # rear axle line
mot = {}
for s, sx in (('l',1),('r',-1)):
    mot[f'rem1{s}']=(0.18*sx, yd-0.14, 0.30); mot[f'rem2{s}']=(0.18*sx, yd+0.16, 0.30)
    mot[f'rem3{s}']=(0.18*sx, yd-0.14, 0.50); mot[f'rem4{s}']=(0.18*sx, yd+0.16, 0.50)
RDIFF=(0.0, yd, 0.40)
batt = {}
for j, y in enumerate((-0.80, 0.0, 0.80)):
    for s, sx in (('l',1),('r',-1)): batt[f'bat{j+1}{s}']=(0.30*sx, y, 0.32)
BATT_N_KG = BATT_KG/len(batt)
def near(p, k=5):
    return sorted(LATTICE, key=lambda n: math.dist(LATTICE[n], p))[:k]
def pos(p): return f"{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}"
L=[]; w=L.append
mass_m = 8*MOTOR_NODE_KG+RDIFF_KG
w('{')
# ---------------- motor
w('"bmwi3_motor_R": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 rear electric motor (125 kW / 250 Nm ESTIMATE, DRAFT)","value":1000},')
w('    "slotType":"bmwi3_engine",')
w('    // DRAFT. Motor keys: SAMPLE_REFERENCE (eSBR) + forum, not DOCS. Torque curve/maxRPM ESTIMATE. Not tested in BeamNG.')
w('    "slots":[["type","default","description"],["bmwi3_differential_R","bmwi3_differential_R","Rear Differential",{"coreSlot":true}]],')
w('    "powertrain":[["type","name","inputName","inputIndex"],["electricMotor","rearMotor","dummy",0]],')
w('    "rearMotor":{')
w('        "torque":[["rpm","torque"],'+",".join(f"[{a},{b}]" for a,b in torque)+'],')
w(f'        "maxRPM":{MAXRPM},"maxRegenPower":50,"maxRegenTorque":120,"inertia":0.08,"friction":2,"dynamicFriction":0.0005,"electricalEfficiency":0.95,')
w('        "torqueReactionNodes:":["rem1l","rem1r","rem4r"],"energyStorage":"mainBattery","uiName":"Rear Motor",')
w('    },')
w('    "vehicleController":{"shiftLogicName":"electricMotor","motorNames":["rearMotor"],"topSpeedLimitReverse":15,"defaultRegen":0.3,"brakeRegenCoef":0.3},')
NODE_HDR = '{"selfCollision":false},{"collision":false},{"nodeMaterial":"|NM_METAL"},{"frictionCoef":0.5},'
BEAM_HDR = '{"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},'
def motor_nodes_beams(with_rdiff=False):
    w(f'    "nodes":[["id","posX","posY","posZ"],{NODE_HDR}{{"group":"bmwi3_rear_motor"}},')
    w(f'        {{"nodeWeight":{MOTOR_NODE_KG}}},')
    for n,p in mot.items(): w(f'        ["{n}",{pos(p)}],')
    if with_rdiff: w(f'        {{"group":"bmwi3_rear_diff"}},{{"nodeWeight":{RDIFF_KG}}},["rdiff",{pos(RDIFF)}],')
    w('        {"group":""},],')
    w(f'    "beams":[["id1:","id2:"],{BEAM_HDR}')
    w('        {"beamSpring":2001000,"beamDamp":100,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
    names=list(mot)
    for i in range(len(names)):
        for j in range(i+1,len(names)): w(f'        ["{names[i]}","{names[j]}"],')
    if with_rdiff:
        for n in mot: w(f'        ["rdiff","{n}"],')
    w('        {"beamSpring":1501000,"beamDamp":100,"beamDeform":80000,"beamStrength":"FLT_MAX"},')
    anch=set()
    for n,p in mot.items():
        for k in near(p): anch.add((n,k))
    for a,b in sorted(anch): w(f'        ["{a}","{b}"],')
    w('    ],')
motor_nodes_beams()
w('},')
# ---------------- BISECT variant (session 8): same nodes/beams/mass incl. rdiff, but no powertrain devices, no vehicleController, no child slots
w('"bmwi3_motor_R_inert": {')
w('    "information":{"authors":"bmwi3 project","name":"BISECT: inert rear motor block (mass only, no powertrain)","value":0},')
w('    "slotType":"bmwi3_engine",')
w('    // Use only with bmwi3_wheeldata_R_nopt or _all (no torque reaction, no wheel shafts). Not drivable by design.')
motor_nodes_beams(with_rdiff=True)
w('},')
# ---------------- differential
w('"bmwi3_differential_R": {')
w('    "information":{"authors":"bmwi3 project","name":"Open Rear Differential (single-speed reduction)","value":0},')
w('    "slotType":"bmwi3_differential_R",')
w('    "slots":[["type","default","description"],["bmwi3_finaldrive_R","bmwi3_finaldrive_R","Rear Final Drive",{"coreSlot":true}],["bmwi3_halfshafts_R","bmwi3_halfshafts_R","Rear Halfshafts"]],')
w('    "powertrain":[["type","name","inputName","inputIndex"],["differential","differential_R","rearMotor",1,{"diffType":"open","uiName":"Rear Differential","defaultVirtualInertia":0.25}]],')
w('    "differential_R":{"friction":1.9,"dynamicFriction":0.0012,"torqueLossCoef":0.017},')
w(f'    "nodes":[["id","posX","posY","posZ"],{{"selfCollision":false}},{{"collision":false}},{{"nodeMaterial":"|NM_METAL"}},{{"frictionCoef":0.5}},{{"group":"bmwi3_rear_diff"}},{{"nodeWeight":{RDIFF_KG}}},["rdiff",{pos(RDIFF)}],{{"group":""}},],')
w('    "beams":[["id1:","id2:"],{"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},{"beamSpring":2001000,"beamDamp":100,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
for n in mot: w(f'        ["rdiff","{n}"],')
w('    ],')
w('},')
w('"bmwi3_finaldrive_R": {')
w('    "information":{"authors":"bmwi3 project","name":"9.665:1 Rear Final Drive","value":0},')
w('    "slotType":"bmwi3_finaldrive_R",')
w(f'    "differential_R":{{"gearRatio":{GEAR}}},')
w('},')
w('"bmwi3_halfshafts_R": {')
w('    "information":{"authors":"bmwi3 project","name":"Rear Halfshafts (powertrain shafts only, no halfshaft beams yet)","value":0},')
w('    "slotType":"bmwi3_halfshafts_R",')
w('    "powertrain":[["type","name","inputName","inputIndex"],')
w('        ["shaft","wheelaxleRL","differential_R",1,{"uiName":"Rear Left Halfshaft","friction":1.29,"dynamicFriction":0.0017}],')
w('        ["shaft","wheelaxleRR","differential_R",2,{"uiName":"Rear Right Halfshaft","friction":1.29,"dynamicFriction":0.0017}],')
w('    ],')
w('},')
# ---------------- battery
w('"bmwi3_battery_120": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 120Ah battery (37.9 kWh usable / 42.2 kWh gross, ESTIMATE mass)","value":0},')
w('    "slotType":"bmwi3_battery",')
w('    "energyStorage":[["type","name"],["electricBattery","mainBattery"]],')
w('    "variables":[["name","type","unit","category","default","min","max","title","description"],["$fuel","range","kWh","Chassis",37.9,0,37.9,"Battery Level","Initial battery charge",{"stepDis":0.5}]],')
w('    "mainBattery":{"energyType":"electricEnergy","batteryCapacity":37.9,"startingCapacity":"$fuel"},')
w(f'    "nodes":[["id","posX","posY","posZ"],{{"selfCollision":false}},{{"collision":false}},{{"nodeMaterial":"|NM_METAL"}},{{"frictionCoef":0.5}},{{"group":"bmwi3_battery"}},{{"nodeWeight":{BATT_N_KG:.3f}}},')
for n,p in batt.items(): w(f'        ["{n}",{pos(p)}],')
w('        {"group":""},],')
w('    "beams":[["id1:","id2:"],{"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},{"beamSpring":1501000,"beamDamp":100,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
bn=list(batt)
for i in range(len(bn)):
    for j in range(i+1,len(bn)): w(f'        ["{bn[i]}","{bn[j]}"],')
ba=set()
for n,p in batt.items():
    for k in near(p): ba.add((n,k))
for a,b in sorted(ba): w(f'        ["{a}","{b}"],')
w('    ],')
w('},')
w('}')
open(f"{OUT}/bmwi3_drivetrain.jbeam",'w').write("\n".join(L)+"\n")
# ---- mass budget
bud=json.load(open(f"{OUT}/mass_budget.json"))
mm=8*MOTOR_NODE_KG+RDIFF_KG
ym=sum(MOTOR_NODE_KG*p[1] for p in mot.values())+RDIFF_KG*RDIFF[1]
zm=sum(MOTOR_NODE_KG*p[2] for p in mot.values())+RDIFF_KG*RDIFF[2]
bm=BATT_KG; bym=sum(BATT_N_KG*p[1] for p in batt.values()); bzm=sum(BATT_N_KG*p[2] for p in batt.values())
bud['extra']={'motor_diff':dict(mass=mm,y_moment=ym,z_moment=zm),'battery':dict(mass=bm,y_moment=bym,z_moment=bzm)}
json.dump(bud,open(f"{OUT}/mass_budget.json",'w'),indent=1)
vkmh=MAXRPM/GEAR*2*math.pi*TIRE_R/60*3.6
print(f"motor+diff {mm:.0f} kg, battery {bm:.0f} kg; maxRPM {MAXRPM} -> {vkmh:.1f} km/h at {GEAR}:1 (r={TIRE_R:.4f} m)")
print(f"torque at wheels (both) {250*GEAR:.0f} Nm peak; force {250*GEAR/TIRE_R:.0f} N; accel limit ~ {250*GEAR/TIRE_R/1270/9.81:.2f} g (before losses/traction)")
