#!/usr/bin/env python3
"""Generates bmwi3_drivetrain.jbeam: rear electric motor, open rear differential, 9.665:1 final drive, halfshaft shafts,
battery pack (energyStorage mainBattery). Run after gen_suspension.py (adds its masses to mass_budget.json) and before gen_chassis.py.
Evidence labels: electricMotor/differential/shaft keys = SAMPLE_REFERENCE (eSBR) + forum corroboration, NOT official DOCS pages;
energyStorage/electricBattery keys = DOCS (energystorage page); vehicleController electricMotor keys = DOCS (shift logic page).
All numbers ESTIMATE. Not tested in BeamNG."""
import sys, json, math
import numpy as np
from bmwi3_params import *
from bmwi3_structure import anchors, zone_nodes
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
MOTOR_NODE_KG, RDIFF_KG, RTRA_KG = 7.0, 12.0, 8.0   # ESTIMATE: motor+inverter+gear ~68 kg + rtra transaxle 8 kg (real i3 value UNKNOWN)
BATT_KG = 280.0                              # ESTIMATE: 42.2 kWh gross pack (real mass UNKNOWN)
MOUNT_DEFORM = 40000                         # [N] per motor-mount beam: ~8x the drive-torque load, yields in a crash
MOUNT_DAMP = 300                             # [Ns/m] rubber mounts; SBR4 electric motor mounts use 500-1000
GEAR = 9.665                                 # project target reduction ratio
MAXRPM = 11000                               # Soft speed limiter at ~150 km/h (dossier S26: top speed 150 km/h limited).
                                            # Real motor hard limit ~11400 rpm (dossier, Low); BeamNG has no separate hard limiter,
                                            # so maxRPM=11000 matches the electronic speed limiter the driver feels.
torque = [[0,250],[1000,250],[2000,250],[3000,250],[4000,250],[4500,250],[4775,250],
          [5000,239],[6000,199],[7000,170],[8000,149],[9000,133],[10000,119],[11000,109]]
    # Session 12 (Phase A tuning): per BMW Media Information 11/2018 (dossier S26, High confidence).
    # 250 Nm flat plateau 0-4775 rpm (i3 base); constant 125 kW from 4775-11000 rpm (torque tapers as 1/rpm).
    # 11400 rpm values per dossier trace (Low confidence) trimmed to maxRPM=11000 for top-speed limiter.
yd = (Y_R)                                    # rear axle line
mot = {}
for s, sx in (('l',1),('r',-1)):
    mot[f'rem1{s}']=(0.18*sx, yd-0.14, 0.30); mot[f'rem2{s}']=(0.18*sx, yd+0.16, 0.30)
    mot[f'rem3{s}']=(0.18*sx, yd-0.14, 0.50); mot[f'rem4{s}']=(0.18*sx, yd+0.16, 0.50)
RDIFF=(0.0, yd, 0.40)
# Session 10 fix (F.2): transaxle node 'rtra', forward of diff, below motor cube.
# Pattern matches eSBR 'tra1' (0, yd-0.165, 0.19). Anchored to far-off-axis body nodes for yaw resistance.
RTRA=(0.0, yd-0.185, 0.30)
batt = {}
for j, y in enumerate((-0.80, 0.0, 0.80)):
    for s, sx in (('l',1),('r',-1)): batt[f'bat{j+1}{s}']=(0.30*sx, y, 0.32)
BATT_N_KG = BATT_KG/len(batt)
BATTERY_FRAME = zone_nodes('cell', 'sill')    # the pack hangs in the floor frame of the cell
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
w('        "torqueReactionNodes:":["rtra","rem4l","rem4r"],"energyStorage":"mainBattery","uiName":"Rear Motor",')
# Session 10 fix (F.4): motor torque reaction now uses [rtra, rem4l, rem4r] (matches eSBR pattern [tra1, rem4r, rem4l]).
# Decouples motor reaction from wheel reaction (no shared node with the wheel's torqueArm/torqueArm2).
w('    },')
w('    "vehicleController":{"shiftLogicName":"electricMotor","motorNames":["rearMotor"],"topSpeedLimitReverse":15,"defaultRegen":0.3,"brakeRegenCoef":0.3},')
NODE_HDR = '{"selfCollision":false},{"collision":false},{"nodeMaterial":"|NM_METAL"},{"frictionCoef":0.5},'
BEAM_HDR = '{"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},'
def motor_nodes_beams(with_rdiff=False):
    w(f'    "nodes":[["id","posX","posY","posZ"],{NODE_HDR}{{"group":"bmwi3_rear_motor"}},')
    w(f'        {{"nodeWeight":{MOTOR_NODE_KG}}},')
    for n,p in mot.items(): w(f'        ["{n}",{pos(p)}],')
    if with_rdiff:
        w(f'        {{"group":"bmwi3_rear_diff"}},{{"nodeWeight":{RDIFF_KG}}},["rdiff",{pos(RDIFF)}],')
    # Session 10 fix (F.2): transaxle node rtra (always emitted, in its own group)
    w(f'        {{"group":"bmwi3_transaxle_R"}},{{"nodeWeight":{RTRA_KG}}},["rtra",{pos(RTRA)}],')
    w('        {"group":""},],')
    w(f'    "beams":[["id1:","id2:"],{BEAM_HDR}')
    # stiff internal cube beams (2 MN/m) + rtra-rdiff link
    w('        {"beamSpring":2001000,"beamDamp":100,"beamDeform":"FLT_MAX","beamStrength":"FLT_MAX"},')
    names=list(mot)
    for i in range(len(names)):
        for j in range(i+1,len(names)): w(f'        ["{names[i]}","{names[j]}"],')
    if with_rdiff:
        for n in mot: w(f'        ["rdiff","{n}"],')
    w(f'        ["rtra","rdiff"],')   # transaxle-to-diff link (stiff, 2 MN/m)
    # bottom 4 cube corners anchored to the rear motor subframe rs1/rs2 of the body structure (stiff 3 MN/m)
    w(f'        {{"beamSpring":3001000,"beamDamp":{MOUNT_DAMP},"beamDeform":{MOUNT_DEFORM},"beamStrength":"FLT_MAX"}},')
    sub_anchors = [
        ('rem1l','rs1l'),('rem1l','rs2l'),
        ('rem2l','rs1l'),('rem2l','rs2l'),
        ('rem1r','rs1r'),('rem1r','rs2r'),
        ('rem2r','rs1r'),('rem2r','rs2r'),
    ]
    for a,b in sub_anchors: w(f'        ["{a}","{b}"],')
    # top 4 cube corners anchored to the body structure (soft 1.5 MN/m)
    w(f'        {{"beamSpring":1501000,"beamDamp":{MOUNT_DAMP},"beamDeform":{MOUNT_DEFORM},"beamStrength":"FLT_MAX"}},')
    top_corners = ['rem3l','rem4l','rem3r','rem4r']
    anch=set()
    for n in top_corners:
        for k in anchors(mot[n]): anch.add((n,k))
    for a,b in sorted(anch): w(f'        ["{a}","{b}"],')
    # rtra anchored to far-off-axis body nodes (mix of stiff limiters + soft mounts)
    # Stiff |SUPPORT limiters to fore/aft center nodes (in-plane with motor shaft, resists translation)
    w('        {"beamPrecompression":1,"beamType":"|SUPPORT","beamLongBound":1.0,"beamShortBound":1.0},')
    w(f'        {{"beamSpring":5001000,"beamDamp":120,"beamDeform":{MOUNT_DEFORM},"beamStrength":"FLT_MAX"}},')
    for k in ('f5','rx1'): w(f'        ["rtra","{k}"],')
    # Soft |NORMAL mounts to side body nodes (off-axis, give long lever arm about motor shaft = yaw resistance)
    w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
    w(f'        {{"beamSpring":500100,"beamDamp":{MOUNT_DAMP},"beamDeform":{MOUNT_DEFORM},"beamStrength":"FLT_MAX"}},')
    for k in ('f5l','f5r','rx1l','rx1r'): w(f'        ["rtra","{k}"],')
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
# Session 10 fix (F.8): halfshaft beams (rw1l/rw1r to rdiff) -- physical load path from wheel hub to diff,
# matching SBR sbr_differential_R.jbeam lines 315-316. optional:true so configs without diff don't fail.
# Session 15: these were plain NORMAL beams at 2 MN/m, i.e. a fixed-length rod from hub to diff. The hub's arc on the
# wishbones does not keep that length, so under throttle squat the rod pulled the hub in/out -> toe/camber wobble of
# the rear wheels. eSBR uses BOUNDED beams with zero spring that only act outside +-2 % (plunging CV joint).
w('        {"beamPrecompression":1,"beamType":"|BOUNDED","beamLongBound":0.03,"beamShortBound":0.03},')
w('        {"beamSpring":0,"beamDamp":0,"beamDeform":3600,"beamStrength":9500},')
w('        {"beamLimitSpring":7501000,"beamLimitDamp":250},')
w('        ["rw1l","rdiff",{"name":"halfshaft_RL","breakGroup":"wheel_RL","breakGroupType":1,"deformGroup":"wheelaxleRL","deformationTriggerRatio":0.001,"optional":true}],')
w('        ["rw1r","rdiff",{"name":"halfshaft_RR","breakGroup":"wheel_RR","breakGroupType":1,"deformGroup":"wheelaxleRR","deformationTriggerRatio":0.001,"optional":true}],')
w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
w('    ],')
w('},')
w('"bmwi3_finaldrive_R": {')
w('    "information":{"authors":"bmwi3 project","name":"9.665:1 Rear Final Drive","value":0},')
w('    "slotType":"bmwi3_finaldrive_R",')
w(f'    "differential_R":{{"gearRatio":{GEAR}}},')
w('},')
w('"bmwi3_halfshafts_R": {')
w('    "information":{"authors":"bmwi3 project","name":"Rear Halfshafts (powertrain shafts; physical halfshaft beams live in bmwi3_differential_R)","value":0},')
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
    for k in anchors(p, pool=BATTERY_FRAME): ba.add((n,k))
for a,b in sorted(ba): w(f'        ["{a}","{b}"],')
w('    ],')
w('},')
w('}')
open(f"{OUT}/bmwi3_drivetrain.jbeam",'w').write("\n".join(L)+"\n")
# ---- mass budget
bud=json.load(open(f"{OUT}/mass_budget.json"))
mm=8*MOTOR_NODE_KG+RDIFF_KG+RTRA_KG
ym=sum(MOTOR_NODE_KG*p[1] for p in mot.values())+RDIFF_KG*RDIFF[1]+RTRA_KG*RTRA[1]
zm=sum(MOTOR_NODE_KG*p[2] for p in mot.values())+RDIFF_KG*RDIFF[2]+RTRA_KG*RTRA[2]
bm=BATT_KG; bym=sum(BATT_N_KG*p[1] for p in batt.values()); bzm=sum(BATT_N_KG*p[2] for p in batt.values())
bud['extra']={'motor_diff':dict(mass=mm,y_moment=ym,z_moment=zm),'battery':dict(mass=bm,y_moment=bym,z_moment=bzm)}
json.dump(bud,open(f"{OUT}/mass_budget.json",'w'),indent=1)
vkmh=MAXRPM/GEAR*2*math.pi*TIRE_R/60*3.6
print(f"motor+diff {mm:.0f} kg, battery {bm:.0f} kg; maxRPM {MAXRPM} -> {vkmh:.1f} km/h at {GEAR}:1 (r={TIRE_R:.4f} m)")
print(f"torque at wheels (both) {250*GEAR:.0f} Nm peak; force {250*GEAR/TIRE_R:.0f} N; accel limit ~ {250*GEAR/TIRE_R/1270/9.81:.2f} g (before losses/traction)")