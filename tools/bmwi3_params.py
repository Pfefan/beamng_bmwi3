# Shared constants for the BMW i3 generators. Every number is ESTIMATE unless a comment says otherwise.
# Coordinates: +X left, +Y back, +Z up, forward = -Y. x=0 centre, y=0 mid-wheelbase.
WB=2.570            # wheelbase [m]            (project target)
TRACK_F=1.571       # front track [m]          (project target)
TRACK_R=1.576       # rear track [m]           (project target)
M_TARGET=1270.0     # vehicle mass [kg]        (project target; whether it includes a driver: UNKNOWN)
FRONT_FRAC=0.48     # front weight share       (project target 48/52)
GROUND_Z=0.111      # ground plane height in vehicle coordinates [m] (visual mesh is exported against this)
TIRE_R=0.155*0.70+19*0.0254/2                 # 155/70R19 nominal radius = 0.3498 m (computed from the size code)
RIM_R=19*0.0254/2                             # 0.2413 m
HUB_Z=GROUND_Z+TIRE_R
Y_F=-WB/2; Y_R=WB/2
