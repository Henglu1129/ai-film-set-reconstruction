import json, numpy as np, math, sys
sys.path.insert(0,'.')
from camkeys_v1 import KEYS
FN,FD=27021,1127; OFF=118
def tf(s):  # mm:ss.s -> take frame (float)
    m,x=s.split(':'); t=int(m)*60+float(x); return (t-1570)*FN/FD-OFF
SEG=[("S1",0,2067),("S2",2067,3077),("S3",3077,3540),("S4",3540,4186),("S5",4186,5230),("S6",5230,5941)]
N=5941
def pchip(xk,yk,x):
    from scipy.interpolate import PchipInterpolator
    if len(xk)==1: return np.full_like(x,yk[0],dtype=float)
    return PchipInterpolator(xk,yk,extrapolate=True)(x)
cam={k:np.zeros(N) for k in ["x","y","z","yaw","pitch"]}; seg=np.zeros(N,int)
for si,(S,a,b) in enumerate(SEG):
    ks=KEYS[S]; fk=np.array([tf(k[0]) for k in ks]); fk=np.clip(fk,a,b-1)
    # make strictly increasing
    for i in range(1,len(fk)):
        if fk[i]<=fk[i-1]: fk[i]=fk[i-1]+0.5
    x=np.arange(a,b,dtype=float)
    yaw=np.unwrap(np.radians([k[3] for k in ks]))
    cols={"x":[k[1] for k in ks],"y":[k[2] for k in ks],"yaw":np.degrees(yaw),"pitch":[k[4] for k in ks],"z":[(k[5] if len(k)>5 else 1.15) for k in ks]}
    for c,v in cols.items(): cam[c][a:b]=pchip(fk,np.array(v,float),x)
    seg[a:b]=si
# car world motion (per segment location); speed profile v(t) along heading, heading changes in S4 J-turn
def vprof(t):  # t = film seconds
    T=lambda s: (int(s.split(':')[0])*60+float(s.split(':')[1]))
    pts=[("26:14.9",11),("27:41.1",11),("27:44.0",6),("27:49.5",0),("27:52.0",0),("27:54.0",-2.0),("28:07.0",-3.0),("28:12.0",-7.5),("28:23.2",-8.0),
         ("28:23.3",-8.0),("28:39.5",-8.0),("28:42.5",-3.5),("28:42.6",-3.5),("28:44.5",2.0),("28:50.0",12),("29:09.4",12),
         ("29:09.6",12),("29:30.0",12),("29:36.5",1.5),("29:37.5",0),("29:53.0",0),("29:53.1",0),("30:05.0",0),("30:07.0",2.5),("30:10.0",8.0),("30:22.8",10)]
    xs=[T(p[0]) for p in pts]; ys=[p[1] for p in pts]; return np.interp(t,xs,ys)
t=1570+(np.arange(N)+OFF)*FD/FN
v=vprof(t); dt=FD/FN
head=np.zeros(N)  # car yaw in world (deg), 0 = +Y
ja,jb=int(round(tf("28:42.6"))),int(round(tf("28:45.0")))
head[jb:]=180; head[4186:]=0; ss=np.linspace(0,1,jb-ja); head[ja:jb]=180*(3*ss**2-2*ss**3)
LOC={0:(0,0),1:(2000,0),2:(2000,0),3:(4000,0),4:(6000,-300),5:(6000,0)}
LANE=-1.8
pos=np.zeros((N,2))
for si,(S,a,b) in enumerate(SEG):
    if si in (2,5): p=pos[a-1].copy()  # same location continues
    else: p=np.array([LOC[si][0]+LANE, LOC[si][1]])
    for f in range(a,b):
        h=math.radians(head[f]); p=p+v[f]*dt*np.array([math.sin(h),math.cos(h)])
        pos[f]=p
out={"N":N,"seg":seg.tolist(),"cam":{k:np.round(v_,4).tolist() for k,v_ in cam.items()},
     "car":{"x":np.round(pos[:,0],3).tolist(),"y":np.round(pos[:,1],3).tolist(),"yaw":np.round(head,3).tolist(),"v":np.round(v,3).tolist()}}
json.dump(out,open("traj_v1.json","w"))
for si,(S,a,b) in enumerate(SEG): print(S,"car from",pos[a].round(1),"to",pos[b-1].round(1))
