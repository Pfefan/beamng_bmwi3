# Own explicit-integrator drop test of the generated beam network (NOT BeamNG): tires = vertical spring/damper at wheel centre.
# Usage: drop_test.py [--pc config.pc] file1.jbeam,file2.jbeam,... [T [KT [CT]]]   (dampCutoffHz is not modelled)
import re,json,sys,math,numpy as np
from jbeam_common import load, load_pc, walk_chain
args=sys.argv[1:]; PC=None
if '--pc' in args:
    i=args.index('--pc'); PC=args[i+1]; del args[i:i+2]
files=args[0].split(','); T=float(args[1]) if len(args)>1 else 4.0
KT=float(args[2]) if len(args)>2 else 220000.0; CT=float(args[3]) if len(args)>3 else 1200.0
allparts={}
for f in files: allparts.update(load(f))
chain=walk_chain(allparts,load_pc(PC),lambda m: sys.exit('chain error: '+m))
parts={n:allparts[n] for n in chain}
names=[];P=[];M=[]
for pn,p in parts.items():
    st={}
    for r in p.get('nodes',[])[1:]:
        if isinstance(r,dict): st.update(r); continue
        o=dict(st)
        if len(r)>4: o.update(r[4])
        names.append(r[0]);P.append(r[1:4]);M.append(o.get('nodeWeight',0))
ix={n:i for i,n in enumerate(names)}; P=np.array(P,float); M=np.array(M,float)
WHEEL={'fw1l':0,'fw1ll':0,'fw1r':1,'fw1rr':1,'rw1l':2,'rw1ll':2,'rw1r':3,'rw1rr':3}
for n in WHEEL: M[ix[n]]+=6.0
B=[]
for pn,p in parts.items():
    for sec in ('beams','hydros'):
        st={}
        for r in p.get(sec,[])[1:]:
            if isinstance(r,dict): st.update(r); continue
            o=dict(st)
            if len(r)>2 and isinstance(r[2],dict): o.update(r[2])
            cb=o.get('beamDamp',580); cr=o.get('beamDampRebound',cb)
            B.append((ix[r[0]],ix[r[1]],o.get('beamSpring',4300000),cb,o.get('precompressionRange',0.0),
                      cr,o.get('beamDampFast',cb),o.get('beamDampReboundFast',cr),o.get('beamDampVelocitySplit',1e9)))
B=np.array(B); a=B[:,0].astype(int); b=B[:,1].astype(int); k=B[:,2]; c=B[:,3]; pre=B[:,4]
creb=B[:,5]; cfast=B[:,6]; crebfast=B[:,7]; vsplit=B[:,8]
L0=np.linalg.norm(P[b]-P[a],axis=1); Lrest=L0+pre
ground=0.111; R=0.3498
wc=[(ix['fw1l'],ix['fw1ll']),(ix['fw1r'],ix['fw1rr']),(ix['rw1l'],ix['rw1ll']),(ix['rw1r'],ix['rw1rr'])]
x=P.copy(); v=np.zeros_like(x); dt=0.0005; g=np.array([0,0,-9.81]); steps=int(T/dt)
import os
ramp=float(os.environ.get('RAMP','0.0001')); hist=[]
for s in range(steps):
    t=s*dt; rf=min(1.0,t/ramp)
    d=x[b]-x[a]; L=np.linalg.norm(d,axis=1); u=d/L[:,None]
    rest=L0+pre*rf
    rv=np.sum((v[b]-v[a])*u,axis=1)
    # rv>0 = extension = rebound. Above the split the fast coefficient is the slope (force stays continuous; DOCS graph, interpretation ESTIMATE)
    cs=np.where(rv>0,creb,c); cf=np.where(rv>0,crebfast,cfast); av=np.abs(rv)
    fd=np.sign(rv)*np.where(av>vsplit,cs*vsplit+cf*(av-vsplit),cs*av)
    f=(k*(L-rest)+fd)[:,None]*u
    F=np.zeros_like(x); np.add.at(F,a,f); np.add.at(F,b,-f)
    F+=M[:,None]*g
    wl=[]
    for (i,j) in wc:
        h=(x[i,2]+x[j,2])/2-ground; vz=(v[i,2]+v[j,2])/2
        comp=R-h
        fz=max(0.0,KT*comp-CT*vz) if comp>0 else 0.0
        F[i,2]+=fz/2; F[j,2]+=fz/2; wl.append(fz)
    v+=dt*F/M[:,None]; x+=dt*v
    if not np.isfinite(x).all(): print('NaN at',t); break
    if s%100==0:
        cg=(x*M[:,None]).sum(0)/M.sum()
        hist.append((t,cg[2],*wl,float(np.abs(v).max())))
H=np.array(hist)
print('t[s]  CGz[m]  wheel loads FL FR RL RR [N]   max|v|')
for r in H[::max(1,len(H)//20)]: print('%.2f  %.4f  %6.0f %6.0f %6.0f %6.0f   %.2f'%tuple(r))
z=H[:,1]; late=H[H[:,0]>T*0.6]
print('CGz final %.4f, late-time CGz range %.4f m, late max|v| %.3f m/s'%(z[-1],late[:,1].max()-late[:,1].min(),late[:,-1].max()))
print('static loads expected: F %.0f N each, R %.0f N each'%(1270*.48/2*9.81,1270*.52/2*9.81))
