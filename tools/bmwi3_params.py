# Shared constants for the BMW i3 generators. Every number is ESTIMATE unless a comment says otherwise.
# Coordinates: +X left, +Y back, +Z up, forward = -Y. x=0 centre, y=0 mid-wheelbase.
WB=2.570            # wheelbase [m]            (project target)
TRACK_F=1.571       # front track [m]          (project target)
TRACK_R=1.576       # rear track [m]           (project target)
GROUND_CLEARANCE=0.139   # [m]                 (project target)
M_TARGET=1270.0     # vehicle mass [kg]        (project target; whether it includes a driver: UNKNOWN)
FRONT_FRAC=0.48     # front weight share       (project target 48/52)
# chassis lattice grid (see gen_chassis.py)
XS=[0.60,0.0,-0.60]; YS=[-1.90,-1.10,-0.40,0.40,1.10,1.90]; ZS=[0.25,0.85,1.45]
FLOOR_Z=ZS[0]
GROUND_Z=FLOOR_Z-GROUND_CLEARANCE            # ground plane height in vehicle coordinates
TIRE_R=0.155*0.70+19*0.0254/2                 # 155/70R19 nominal radius = 0.3498 m (computed from the size code)
RIM_R=19*0.0254/2                             # 0.2413 m
HUB_Z=GROUND_Z+TIRE_R
Y_F=-WB/2; Y_R=WB/2
def lat(i,j,k): return f"c{j+1}{'lcr'[i]}{k+1}"
LATTICE={lat(i,j,k):(XS[i],YS[j],ZS[k]) for i in range(3) for j in range(6) for k in range(3)}
