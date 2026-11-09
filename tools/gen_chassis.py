# SESSION 3 CHANGE: lattice half-width 0.80 -> 0.60 m (ESTIMATE) so the 155/70R19 tires (inner edge ~0.71 m at the hubs) do not intersect chassis collision nodes.
# Generates a wheel-less lattice chassis DRAFT (not a car). Section syntax follows the BeamNG docs
# (Basic Car Tutorial: nodes/beams/triangles/refNodes; slots page: slotType "main"). All numbers are ESTIMATE.
# Coordinates: +X left, +Y back, +Z up, forward = -Y. x=0 centre, y=0 mid-wheelbase.
import itertools, sys
import os, json, math
from bmwi3_params import XS,YS,ZS,M_TARGET,FRONT_FRAC,WB,Y_F,Y_R,LATTICE
# Session 10 fix (F.1): rear subframe. 4-node rectangle wrapping the motor cube at Z=0.30 (cube bottom level).
# Stiff triangulated ring + stiff anchors to lattice nodes with long Y levers (fore/aft of rear axle) for yaw resistance.
# Mirrors eSBR's sbr_subframe_R + sbr_emotor_large_support structural pattern (which BMW i3 previously lacked).
SUB_KG = 8.0  # per subframe node (4 nodes = 32 kg total; ESTIMATE; heavier for integrator stability with stiff beams)
SUBFRAME = [
    ('rsub_fl', ( 0.45, Y_R-0.185, 0.30)),
    ('rsub_fr', (-0.45, Y_R-0.185, 0.30)),
    ('rsub_rl', ( 0.45, Y_R+0.265, 0.30)),
    ('rsub_rr', (-0.45, Y_R+0.265, 0.30)),
]
sub_mass = 4 * SUB_KG
sub_y_mom = sum(SUB_KG * p[1] for _, p in SUBFRAME)
sub_z_mom = sum(SUB_KG * p[2] for _, p in SUBFRAME)
# Mass: lattice carries (target - suspension - wheels). Row weights are linear in y so that the whole vehicle hits the 48/52 CG.
# mass_budget.json is written by gen_suspension.py (run it first). Without it a flat 22 kg/node default is used.
BUD=os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])),'mass_budget.json')
NW=22.0; ROWW=None
if os.path.exists(BUD):
    b=json.load(open(BUD)); ex=b.get('extra',{}); exm=sum(v['mass'] for v in ex.values()); exy=sum(v['y_moment'] for v in ex.values()); exz=sum(v['z_moment'] for v in ex.values())
    mch=M_TARGET-b['suspension_and_wheel_mass_kg']-exm-sub_mass
    mom=M_TARGET*b['cg_target_y']-b['y_moment']-exy-sub_y_mom; sy2=sum(y*y for y in YS)
    NW=mch/54.0; slope=mom/(9*sy2)
    zm=sum(ZS)/3; sz2=sum((z-zm)**2 for z in ZS)*18
    cz=(M_TARGET*b['cg_target_z']-b['z_moment']-exz-sub_z_mom-mch*zm)/sz2      # kg per m, negative = lower layer heavier
    ROWW={(j,k):NW+slope*YS[j]+cz*(ZS[k]-zm) for j in range(6) for k in range(3)}
    assert min(ROWW.values())>5, 'node weights unreasonable'

nm=lambda i,j,k: f"c{j+1}{'lcr'[i]}{k+1}"
P={nm(i,j,k):(XS[i],YS[j],ZS[k]) for i in range(3) for j in range(6) for k in range(3)}
beams=set()
def add(a,b): beams.add(tuple(sorted((a,b))))
for i,j,k in itertools.product(range(3),range(6),range(3)):
    for d in [(1,0,0),(0,1,0),(0,0,1)]:
        a=(i+d[0],j+d[1],k+d[2])
        if a[0]<3 and a[1]<6 and a[2]<3: add(nm(i,j,k),nm(*a))
for i,j,k in itertools.product(range(2),range(5),range(2)):   # unit cells
    c=lambda a,b,cc: nm(i+a,j+b,k+cc)
    for f in [((0,0,0),(1,0,0),(0,1,0),(1,1,0)),((0,0,1),(1,0,1),(0,1,1),(1,1,1)),   # z faces
              ((0,0,0),(1,0,0),(0,0,1),(1,0,1)),((0,1,0),(1,1,0),(0,1,1),(1,1,1)),   # y faces
              ((0,0,0),(0,1,0),(0,0,1),(0,1,1)),((1,0,0),(1,1,0),(1,0,1),(1,1,1))]:  # x faces
        a,b,cc,d=[c(*q) for q in f]; add(a,d); add(b,cc)
    # body diagonals (spatial rigidity)
    for s in [((0,0,0),(1,1,1)),((1,0,0),(0,1,1)),((0,1,0),(1,0,1)),((1,1,0),(0,0,1))]:
        add(c(*s[0]),c(*s[1]))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b): return sum(x*y for x,y in zip(a,b))
cen=(0,0,(ZS[0]+ZS[-1])/2)
tris=[]
def tri(a,b,c):
    n=cross(sub(P[b],P[a]),sub(P[c],P[a])); m=tuple((P[a][t]+P[b][t]+P[c][t])/3-cen[t] for t in range(3))
    tris.append((a,b,c) if dot(n,m)>0 else (a,c,b))   # CCW seen from outside (right-handed frame, outward normal)
def face(g):
    for a,b,c,d in g: tri(a,b,c); tri(a,c,d)
quads=[]
for j in range(5):
    for k in range(2):
        for i in range(2):
            pass
for j in range(5):
    for i in range(2):
        for k,lvl in [(0,0),(2,2)]:   # floor and roof
            kk=k; quads.append((nm(i,j,kk),nm(i+1,j,kk),nm(i+1,j+1,kk),nm(i,j+1,kk)))
for j in range(5):
    for k in range(2):
        for i in (0,2): quads.append((nm(i,j,k),nm(i,j+1,k),nm(i,j+1,k+1),nm(i,j,k+1)))   # sides
for i in range(2):
    for k in range(2):
        for j in (0,5): quads.append((nm(i,j,k),nm(i+1,j,k),nm(i+1,j,k+1),nm(i,j,k+1)))   # front/back
face([q for q in quads])
tris=list(dict.fromkeys(tris))
out=[]
w=out.append
w('{')
w('"bmwi3_chassis": {')
w('    "information":{"authors":"bmwi3 project","name":"BMW i3 chassis (lattice draft + suspension slots)","value":1000},')
w('    "slotType":"main",')
w('    // DRAFT: NOT a verified drivable car. Suspension slots added (session 3); no powertrain/flexbodies/config/info yet. All values ESTIMATE. Not tested in BeamNG.')
w('    "slots":[')
w('        ["type","default","description"],')
w('        ["bmwi3_suspension_F","bmwi3_suspension_F","Front Suspension"],')
w('        ["bmwi3_suspension_R","bmwi3_suspension_R","Rear Suspension"],')
w('        ["bmwi3_engine","bmwi3_motor_R","Rear Electric Motor",{"coreSlot":true}],')
w('        ["bmwi3_battery","bmwi3_battery_120","Battery Pack",{"coreSlot":true}],')
w('        ["bmwi3_interior","bmwi3_interior","Interior (dashboard, steering column)",{"coreSlot":true}],')
w('    ],')
w('    "controller":[["fileName"],["vehicleController",{}]],')   # SAMPLE_REFERENCE (eSBR main part); game log showed "No controllers found, adding a dummy controller" without it
w('    "refNodes":[')
w('        ["ref:","back:","left:","up:"],')
w('        ["c3c1","c4c1","c3l1","c3c2"],')
w('    ],')
w('    "nodes":[')
w('        ["id","posX","posY","posZ"],')
w('        {"selfCollision":true},{"collision":true},{"nodeMaterial":"|NM_METAL"},{"frictionCoef":0.6},')
w('        {"group":"bmwi3_chassis"},')
curw=None
for n,(x,y,z) in P.items():
    j=YS.index(y); k=ZS.index(z); wt=round(ROWW[(j,k)],3) if ROWW else NW
    if wt!=curw: w(f'        {{"nodeWeight":{wt}}},'); curw=wt
    w(f'        ["{n}",{x:.3f},{y:.3f},{z:.3f}],')
# Session 10 fix (F.1): rear subframe nodes (4 nodes, 8 kg each, 32 kg total)
w('        {"group":"bmwi3_subframe_R"},')
w(f'        {{"nodeWeight":{SUB_KG}}},')
for n,p in SUBFRAME: w(f'        ["{n}",{p[0]:.3f},{p[1]:.3f},{p[2]:.3f}],')
w('        {"group":""},')
w('    ],')
w('    "beams":[')
w('        ["id1:","id2:"],')
w('        {"deformLimitExpansion":1.2},')
w('        {"beamPrecompression":1,"beamType":"|NORMAL","beamLongBound":1.0,"beamShortBound":1.0},')
w('        {"beamSpring":1201000,"beamDamp":150},')
w('        {"beamDeform":50000,"beamStrength":"FLT_MAX"},')
for a,b in sorted(beams): w(f'        ["{a}","{b}"],')
# Session 10 fix (F.1): rear subframe beams. Stiff (3 MN/m) triangulated rectangle + anchors to lattice (2 MN/m).
# Front subframe nodes anchor FORWARD to c4X1 (long Y lever); rear nodes anchor REARWARD to c6X1 (long Y lever).
# This gives the subframe (and the motor cube mounted to it) strong yaw resistance about the motor shaft.
w('        {"beamSpring":3001000,"beamDamp":120},')
w('        {"beamDeform":80000,"beamStrength":"FLT_MAX"},')
# subframe rectangle (4 edges) + 2 diagonals = 6 beams (stiff 3 MN/m)
sub_beams = [
    ('rsub_fl','rsub_fr'),('rsub_fr','rsub_rr'),('rsub_rr','rsub_rl'),('rsub_rl','rsub_fl'),
    ('rsub_fl','rsub_rr'),('rsub_fr','rsub_rl'),
]
for a,b in sub_beams: w(f'        ["{a}","{b}"],')
# subframe-to-lattice anchors: 3 per subframe node (2 MN/m for integrator stability)
w('        {"beamSpring":2001000,"beamDamp":100},')
sub_anchors = [
    ('rsub_fl','c5l1'),('rsub_fl','c5c1'),('rsub_fl','c4l1'),
    ('rsub_fr','c5r1'),('rsub_fr','c5c1'),('rsub_fr','c4r1'),
    ('rsub_rl','c5l1'),('rsub_rl','c5c1'),('rsub_rl','c6l1'),
    ('rsub_rr','c5r1'),('rsub_rr','c5c1'),('rsub_rr','c6r1'),
]
for a,b in sub_anchors: w(f'        ["{a}","{b}"],')
w('    ],')
w('    "triangles":[')
w('        ["id1:","id2:","id3:"],')
w('        {"dragCoef":10},{"groundModel":"metal"},{"triangleType":"NORMALTYPE"},')
for a,b,c in tris: w(f'        ["{a}","{b}","{c}"],')
w('    ],')
w('},')
w('}')
open(sys.argv[1],'w').write("\n".join(out)+"\n")
print(len(P),'nodes',len(beams),'beams',len(tris),'tris','NW0=%.3f'%NW)