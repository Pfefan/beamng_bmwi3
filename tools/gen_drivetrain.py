#!/usr/bin/env python3
"""Generates bmwi3_drivetrain.jbeam: rear electric motor, open differential, 9.665:1 final drive, halfshafts, and 120Ah battery."""
import sys, json, math
from bmwi3_params import *
from bmwi3_structure import anchors, zone_nodes

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

MOTOR_NODE_KG, RDIFF_KG, RTRA_KG = 7.0, 12.0, 8.0
BATT_KG = 274.0
MOUNT_DEFORM = 40000
MOUNT_DAMP = 300
GEAR = 9.665
MAXRPM = 11000  # caps top speed at ~150 km/h (i3 electronic limiter)

torque = [
    [0, 250], [1000, 250], [2000, 250], [3000, 250], [4000, 250], [4500, 250], [4775, 250],
    [5000, 239], [6000, 199], [7000, 170], [8000, 149], [9000, 133], [10000, 119], [11000, 109],
]

yd = Y_R
mot = {}
for s, sx in (('l', 1), ('r', -1)):
    mot[f'rem1{s}'] = (0.18 * sx, yd - 0.14, 0.30)
    mot[f'rem2{s}'] = (0.18 * sx, yd + 0.16, 0.30)
    mot[f'rem3{s}'] = (0.18 * sx, yd - 0.14, 0.50)
    mot[f'rem4{s}'] = (0.18 * sx, yd + 0.16, 0.50)
RDIFF = (0.0, yd, 0.40)
RTRA = (0.0, yd - 0.185, 0.30)

batt = {}
for j, y in enumerate((-0.80, 0.0, 0.80)):
    for s, sx in (('l', 1), ('r', -1)):
        batt[f'bat{j+1}{s}'] = (0.30 * sx, y, 0.32)
BATT_N_KG = BATT_KG / len(batt)
BATTERY_FRAME = zone_nodes('cell', 'sill')

def pos(p): return f"{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}"

L = []
w = L.append
NODE_HDR = '{"selfCollision":false},{"collision":false},{"nodeMaterial":"|NM_METAL"},{"frictionCoef":0.5},'
BEAM_HDR = '{"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},'

def motor_nodes_beams(with_rdiff=False):
    w(f'    "nodes":[["id","posX","posY","posZ"],{NODE_HDR}{{"group":"bmwi3_rear_motor"}},')
    w(f'        {{"nodeWeight":{MOTOR_NODE_KG}}},')
    for n, p in mot.items():
        w(f'        ["{n}",{pos(p)}],')
    if with_rdiff:
        w(f'        {{"group":"bmwi3_rear_diff"}},{{"nodeWeight":{RDIFF_KG}}},["rdiff",{pos(RDIFF)}],')
    w(f'        {{"group":"bmwi3_transaxle_R"}},{{"nodeWeight":{RTRA_KG}}},["rtra",{pos(RTRA)}],')
    w('        {"group":""},],')
    w(f'    "beams":[["id1:","id2:"],{BEAM_HDR}')
    w('        {"beamSpring":2001000,"beamDamp":100,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
    names = list(mot)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            w(f'        ["{names[i]}","{names[j]}"],')
    if with_rdiff:
        for n in mot:
            w(f'        ["rdiff","{n}"],')
    w('        ["rtra","rdiff"],')
    for n in ('rem1l', 'rem1r', 'rem3l', 'rem3r'):
        w(f'        ["rtra","{n}"],')
    w(f'        {{"beamSpring":3001000,"beamDamp":{MOUNT_DAMP},"beamDeform":{MOUNT_DEFORM},"beamStrength":"FLT_MAX"}},')
    for a, b in (
        ('rem1l', 'rs1l'), ('rem1l', 'rs2l'), ('rem2l', 'rs1l'), ('rem2l', 'rs2l'),
        ('rem1r', 'rs1r'), ('rem1r', 'rs2r'), ('rem2r', 'rs1r'), ('rem2r', 'rs2r'),
    ):
        w(f'        ["{a}","{b}"],')
    w(f'        {{"beamSpring":1501000,"beamDamp":{MOUNT_DAMP},"beamDeform":{MOUNT_DEFORM},"beamStrength":"FLT_MAX"}},')
    anch = {(n, k) for n in ('rem3l', 'rem4l', 'rem3r', 'rem4r') for k in anchors(mot[n])}
    for a, b in sorted(anch):
        w(f'        ["{a}","{b}"],')
    w('        {"beamPrecompression":1,"beamType":"|SUPPORT","beamLongBound":1.0,"beamShortBound":1.0},')
    w(f'        {{"beamSpring":5001000,"beamDamp":120,"beamDeform":{MOUNT_DEFORM},"beamStrength":"FLT_MAX"}},')
    for k in ('f5', 'rx1'):
        w(f'        ["rtra","{k}"],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w(f'        {{"beamSpring":500100,"beamDamp":{MOUNT_DAMP},"beamDeform":{MOUNT_DEFORM},"beamStrength":"FLT_MAX"}},')
    for k in ('f5l', 'f5r', 'rx1l', 'rx1r'):
        w(f'        ["rtra","{k}"],')
    w('    ],')

w('{')
w('"bmwi3_motor_R": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 rear electric motor (125 kW / 250 Nm)","value":1000},')
w('    "slotType":"bmwi3_engine",')
w('    "slots":[["type","default","description"],["bmwi3_differential_R","bmwi3_differential_R","Rear Differential",{"coreSlot":true}]],')
w('    "powertrain":[["type","name","inputName","inputIndex"],["electricMotor","rearMotor","dummy",0]],')
w('    "rearMotor":{')
w('        "torque":[["rpm","torque"],' + ",".join(f"[{a},{b}]" for a, b in torque) + '],')
w(f'        "maxRPM":{MAXRPM},"maxRegenPower":50,"maxRegenTorque":88,"inertia":0.08,"friction":2,"dynamicFriction":0.0005,"electricalEfficiency":0.95,')
w('        "torqueReactionNodes:":["rtra","rem4l","rem4r"],"energyStorage":"mainBattery","uiName":"Rear Motor",')
w('    },')
w('    "vehicleController":{"shiftLogicName":"electricMotor","motorNames":["rearMotor"],"topSpeedLimitReverse":15,"onePedalRegenCoef":0.92,"onePedalFrictionBrakeCoef":0.15,"brakeRegenCoef":1.0,"regenStrengthLevels":3,"defaultRegenStrength":3,"regenThrottleNeutralPoint":0.10},')
motor_nodes_beams()
w('},')
w('"bmwi3_motor_R_inert": {')
w('    "information":{"authors":"bmwi3 project","name":"BISECT: inert rear motor block (mass only)","value":0},')
w('    "slotType":"bmwi3_engine",')
motor_nodes_beams(with_rdiff=True)
w('},')
def emit_diff(part_name, ui_name, diff_type, extra_props=""):
    w(f'"{part_name}": {{')
    w(f'    "information":{{"authors":"bmwi3 project","name":"{ui_name}","value":0}},')
    w('    "slotType":"bmwi3_differential_R",')
    w('    "slots":[["type","default","description"],["bmwi3_finaldrive_R","bmwi3_finaldrive_R","Rear Final Drive",{"coreSlot":true}],["bmwi3_halfshafts_R","bmwi3_halfshafts_R","Rear Halfshafts"]],')
    w(f'    "powertrain":[["type","name","inputName","inputIndex"],["differential","differential_R","rearMotor",1,{{"diffType":"{diff_type}","uiName":"Rear Differential","defaultVirtualInertia":0.25{extra_props}}}]],')
    w('    "differential_R":{"friction":1.9,"dynamicFriction":0.0012,"torqueLossCoef":0.017},')
    w(f'    "nodes":[["id","posX","posY","posZ"],{{"selfCollision":false}},{{"collision":false}},{{"nodeMaterial":"|NM_METAL"}},{{"frictionCoef":0.5}},{{"group":"bmwi3_rear_diff"}},{{"nodeWeight":{RDIFF_KG}}},["rdiff",{pos(RDIFF)}],{{"group":""}},],')
    w('    "beams":[["id1:","id2:"],{"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},{"beamSpring":2001000,"beamDamp":100,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
    for n in mot:
        w(f'        ["rdiff","{n}"],')
    # Zero-spring |BOUNDED halfshafts allow +-3% plunging CV travel without fighting the suspension arc.
    w('        {"beamPrecompression":1,"beamType":"|BOUNDED","beamLongBound":0.03,"beamShortBound":0.03},')
    w('        {"beamSpring":0,"beamDamp":0,"beamDeform":3600,"beamStrength":9500},')
    w('        {"beamLimitSpring":7501000,"beamLimitDamp":250},')
    w('        ["rw1l","rdiff",{"name":"halfshaft_RL","breakGroup":"wheel_RL","breakGroupType":1,"deformGroup":"wheelaxleRL","deformationTriggerRatio":0.001,"optional":true}],')
    w('        ["rw1r","rdiff",{"name":"halfshaft_RR","breakGroup":"wheel_RR","breakGroupType":1,"deformGroup":"wheelaxleRR","deformationTriggerRatio":0.001,"optional":true}],')
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w('    ],')
    w('},')

emit_diff("bmwi3_differential_R", "Open Rear Differential (single-speed reduction)", "open")
emit_diff("bmwi3_differential_R_lsd", "Limited-Slip Rear Differential (2-way LSD)", "lsd", ',"lsdPreload":80,"lsdLockCoef":0.35,"lsdRevLockCoef":0.20')
emit_diff("bmwi3_differential_R_welded", "Welded Rear Differential (Locked)", "locked")
w('"bmwi3_finaldrive_R": {')
w('    "information":{"authors":"bmwi3 project","name":"9.665:1 Rear Final Drive","value":0},')
w('    "slotType":"bmwi3_finaldrive_R",')
w(f'    "differential_R":{{"gearRatio":{GEAR}}},')
w('},')
w('"bmwi3_halfshafts_R": {')
w('    "information":{"authors":"bmwi3 project","name":"Rear Halfshafts","value":0},')
w('    "slotType":"bmwi3_halfshafts_R",')
w('    "powertrain":[["type","name","inputName","inputIndex"],')
w('        ["shaft","wheelaxleRL","differential_R",1,{"uiName":"Rear Left Halfshaft","friction":1.29,"dynamicFriction":0.0017}],')
w('        ["shaft","wheelaxleRR","differential_R",2,{"uiName":"Rear Right Halfshaft","friction":1.29,"dynamicFriction":0.0017}],')
w('    ],')
w('},')
w('"bmwi3_battery_120": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 120Ah battery (37.9 kWh usable)","value":0},')
w('    "slotType":"bmwi3_battery",')
w('    "energyStorage":[["type","name"],["electricBattery","mainBattery"]],')
w('    "variables":[["name","type","unit","category","default","min","max","title","description"],["$fuel","range","kWh","Chassis",37.9,0,37.9,"Battery Level","Initial battery charge",{"stepDis":0.5}]],')
w('    "mainBattery":{"energyType":"electricEnergy","batteryCapacity":37.9,"startingCapacity":"$fuel"},')
w(f'    "nodes":[["id","posX","posY","posZ"],{{"selfCollision":false}},{{"collision":false}},{{"nodeMaterial":"|NM_METAL"}},{{"frictionCoef":0.5}},{{"group":"bmwi3_battery"}},{{"nodeWeight":{BATT_N_KG:.3f}}},')
for n, p in batt.items():
    w(f'        ["{n}",{pos(p)}],')
w('        {"group":""},],')
w('    "beams":[["id1:","id2:"],{"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},{"beamSpring":1501000,"beamDamp":100,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
bn = list(batt)
for i in range(len(bn)):
    for j in range(i + 1, len(bn)):
        w(f'        ["{bn[i]}","{bn[j]}"],')
ba = {(n, k) for n, p in batt.items() for k in anchors(p, pool=BATTERY_FRAME)}
for a, b in sorted(ba):
    w(f'        ["{a}","{b}"],')
w('    ],')
w('},')
w('}')
open(f"{OUT}/bmwi3_drivetrain.jbeam", 'w').write("\n".join(L) + "\n")

bud = json.load(open(f"{OUT}/mass_budget.json"))
mm = 8 * MOTOR_NODE_KG + RDIFF_KG + RTRA_KG
ym = sum(MOTOR_NODE_KG * p[1] for p in mot.values()) + RDIFF_KG * RDIFF[1] + RTRA_KG * RTRA[1]
zm = sum(MOTOR_NODE_KG * p[2] for p in mot.values()) + RDIFF_KG * RDIFF[2] + RTRA_KG * RTRA[2]
bm = BATT_KG
bym = sum(BATT_N_KG * p[1] for p in batt.values())
bzm = sum(BATT_N_KG * p[2] for p in batt.values())
bud['extra'] = {
    'motor_diff': dict(mass=mm, y_moment=ym, z_moment=zm),
    'battery': dict(mass=bm, y_moment=bym, z_moment=bzm),
}
json.dump(bud, open(f"{OUT}/mass_budget.json", 'w'), indent=1)
vkmh = MAXRPM / GEAR * 2 * math.pi * TIRE_R / 60 * 3.6
print(f"motor+diff {mm:.0f} kg, battery {bm:.0f} kg; maxRPM {MAXRPM} -> {vkmh:.1f} km/h at {GEAR}:1")
