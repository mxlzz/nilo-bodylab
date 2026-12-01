import json, math, copy, platform, importlib.metadata as md
import numpy as np
import mujoco as mj
DT=.001
def cross(x,y):return float(x[0]*y[1]-x[1]*y[0])
def build(groups,vel,t=0.):
    bs=[]
    for i,g in enumerate(groups):
        C=np.mean([p for _,p in g],axis=0)
        geoms=''.join(f'<geom name="{a}" type="sphere" size=".25" mass="1" pos="{p[0]-C[0]} {p[1]-C[1]} 0" margin="1e-8"/>' for a,p in g)
        bs.append(f'<body name="group{i}" pos="{C[0]} {C[1]} 0"><joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 1 0"/><joint type="hinge" axis="0 0 1"/>{geoms}</body>')
    xml='<mujoco><compiler inertiafromgeom="true"/><option gravity="0 0 0" timestep=".001" integrator="Euler"/><worldbody>'+''.join(bs)+'</worldbody></mujoco>'
    m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m);d.qvel[:]=np.array(vel).ravel();d.time=t;mj.mj_forward(m,d)
    return m,d
def snap(m,d):
    bodies=[]
    for b in range(1,m.nbody):
        k=3*(b-1);v=d.qvel[k:k+2];w=float(d.qvel[k+2]);C=d.xipos[b,:2];I=float(np.sum(d.ximat[b].reshape(3,3)[2]**2*m.body_inertia[b]));M=float(m.body_mass[b]);P=M*v
        bodies.append(dict(M=M,C=C.tolist(),I=I,V=v.tolist(),w=w,P=P.tolist(),L=cross(C,P)+I*w,K=.5*M*float(v@v)+.5*I*w*w,angle=float(d.qpos[k+2])))
    pos={mj.mj_id2name(m,mj.mjtObj.mjOBJ_GEOM,i):d.geom_xpos[i,:2].tolist() for i in range(m.ngeom)}
    cs=[dict(names=[mj.mj_id2name(m,mj.mjtObj.mjOBJ_GEOM,int(a)) for a in (c.geom1,c.geom2)],dist=float(c.dist)) for c in d.contact[:d.ncon]]
    return dict(t=float(d.time),bodies=bodies,pos=pos,P=np.sum([b["P"] for b in bodies],axis=0).tolist(),L=sum(b["L"] for b in bodies),K=sum(b["K"] for b in bodies),contacts=cs)
def case(id):
    a=[0.,0.];b=[.8 if id=="remote" else .7,0.]
    va=[.5,.2,0.] if id=="translating" else [0.,0.,0.]
    vb=[-.5,.2,0.] if id=="translating" else [-1.,0.,4. if id=="spin" else 0.]
    m,d=build([[("A",a)],[("B",b)]],[va,vb]);initial=snap(m,d)
    R=.04 if id=="no-energy" else .1
    inv=dict(structural=.9,fuel=R,waste=.1-R,raw=1.,owner={"A":"A","B":"env"},heat=0.)
    maxerr=0.;contacts_before=0
    for i in range(201):
        z=snap(m,d);t=i*DT
        for name,p,v,bo in (("A",a,va,z["bodies"][0]),("B",b,vb,z["bodies"][1])):
            maxerr=max(maxerr,math.dist(z["pos"][name],np.array(p)+t*np.array(v[:2])),math.dist(bo["V"],v[:2]),abs(bo["w"]-v[2]),abs(bo["angle"]-t*v[2]))
        if i<200:
            contacts_before+=len(z["contacts"]);mj.mj_step(m,d);mj.mj_forward(m,d)
    pre=z;pa,pb=[np.array(pre["pos"][a]) for a in ("A","B")];gap=float(np.linalg.norm(pb-pa)-.5)
    gdist=None
    if hasattr(mj,"mj_geomDistance"):
        gdist=float(mj.mj_geomDistance(m,d,0,1,1.,np.empty(6)))
    reason="no-request" if id=="no-request" else "unavailable" if id=="unavailable" else "remote" if abs(gap)>1e-9 else "no-energy" if 10*R<.5 else None
    base=dict(id=id,initial=initial,pre=pre,inventory0=inv,gap=gap,geom_distance=gdist,max_pre_error=maxerr,contacts_before=contacts_before,reason=reason)
    if reason:
        return dict(base,accepted=False,post=snap(m,d),inventory1=copy.deepcopy(inv))
    inventory1=dict(structural=1.9,fuel=R-.05,waste=.15-R,raw=0.,owner={"A":"A","B":"A"},heat=.5)
    if id=="fixed-label":
        return dict(base,accepted=True,post=snap(m,d),inventory1=inventory1,diagnostic=True)
    C=(pa+pb)/2;I=.05+float(np.sum((pa-C)**2)+np.sum((pb-C)**2));P=np.array(pre["P"]);V=P/2;w=(pre["L"]-cross(C,P))/I
    nm,nd=build([[("A",pa),("B",pb)]],[(*V,w)],pre["t"])
    post=snap(nm,nd);inventory1["heat"]+=pre["K"]-post["K"]
    for _ in range(100):mj.mj_step(nm,nd);mj.mj_forward(nm,nd)
    return dict(base,accepted=True,post=post,inventory1=inventory1,end=snap(nm,nd))
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for id in ("normal","spin","translating","remote","no-energy","unavailable","no-request","fixed-label"):
        print(json.dumps(case(id),sort_keys=True,allow_nan=False))
