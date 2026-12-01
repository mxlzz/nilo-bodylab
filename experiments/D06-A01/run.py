import json,math,platform,importlib.metadata as md
import numpy as np
import mujoco as mj
def build(x,v,t,k,rest,dt):
    bodies=''.join(f'<body name="{a}" pos="{p} 0 0"><joint type="slide" axis="1 0 0"/><geom name="g{a}" type="sphere" size=".25" mass="1"/><site name="s{a}" size=".01"/></body>' for a,p in zip(("A","B"),x))
    tendon=f'<tendon><spatial name="link" stiffness="{k}" springlength="{rest}" damping="0"><site site="sA"/><site site="sB"/></spatial></tendon>' if k else ''
    xml=f'<mujoco><compiler inertiafromgeom="true"/><option gravity="0 0 0" timestep="{dt}" integrator="Euler"/><worldbody>{bodies}</worldbody>{tendon}</mujoco>'
    m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m);d.qvel[:]=v;d.time=t;mj.mj_forward(m,d)
    return m,d
def snap(m,d,k,rest):
    x=d.geom_xpos[:,0].copy();v=d.qvel.copy();ms=m.body_mass[1:];distance=float(x[1]-x[0]);e=distance-rest
    return dict(t=float(d.time),x=x.tolist(),v=v.tolist(),mass=ms.tolist(),P=float(ms@v),C=float(ms@x/sum(ms)),K=float(.5*np.sum(ms*v*v)),U=.5*k*e*e,force=d.qfrc_passive.tolist(),distance=distance,k=k,rest=rest,length=float(d.ten_length[0]) if m.ntendon else None,ntendon=int(m.ntendon),contacts=int(d.ncon))
def case(id,dt):
    k=4.;rest=.5;v0=.05 if id=="low-load" else .2;R0=.03 if id=="low-energy" else .1;R=R0;Q=D=0.;threshold=.1 if id=="tough" else .01;delay=round((.12 if id=="remote" else .02)/dt)
    mat=dict(bulk=.98 if id=="no-precursor" else .93,precursor=0. if id=="no-precursor" else .05,link=.02,waste=0.,B=1.)
    owner={"A":"body","B":"body"};m,d=build([-.25,.25],[-v0,v0],0,k,rest,dt);initial=snap(m,d,k,rest)
    initmat=mat.copy();events=[];broken=None;attempted=False;refx=.5;refu=2*v0;maxerr=maxE=maxP=maxC=maxmass=0.;contacts=0;minstock=min(mat.values());prev=initial;minR=R
    for i in range(1,round(.35/dt)+1):
        refu-=2*k*(refx-rest)*dt;refx+=refu*dt
        mj.mj_step(m,d);mj.mj_forward(m,d);z=snap(m,d,k,rest)
        maxerr=max(maxerr,abs(z["distance"]-refx),abs(z["v"][1]-z["v"][0]-refu),abs(z["force"][0]-k*(refx-rest)),abs(z["force"][1]+k*(refx-rest)),abs(z["t"]-i*dt),abs(z["x"][0]+refx/2),abs(z["x"][1]-refx/2))
        contacts+=z["contacts"];maxP=max(maxP,abs(z["P"]));maxC=max(maxC,abs(z["C"]));maxmass=max(maxmass,abs(sum(z["mass"])-2))
        maxE=max(maxE,abs(R+Q+D+z["K"]+z["U"]-R0-initial["K"]))
        if k and z["U"]>=threshold:
            pre=z;before=dict(R=R,Q=Q,D=D,material=mat.copy(),owner=owner.copy())
            D+=z["U"];mat["waste"]+=mat["link"];mat["link"]=0.;owner["B"]="env";k=0.;m,d=build(z["x"],z["v"],z["t"],k,rest,dt);z=snap(m,d,k,rest)
            if broken is None:broken=i
            events.append(dict(type="fracture",step=i,pre=pre,post=z,before=before,after=dict(R=R,Q=Q,D=D,material=mat.copy(),owner=owner.copy())))
        if broken is not None and not attempted and i==broken+delay:
            attempted=True;pre=z;before=dict(R=R,Q=Q,D=D,material=mat.copy(),owner=owner.copy())
            why="disabled" if id=="no-repair" else "reach" if z["distance"]>.59 else "precursor" if mat["precursor"]<.02 else "reserve" if R<.05 else None
            if why is None:
                mat["precursor"]-=.02;mat["link"]+=.02;R-=.05;Q+=.05;owner["B"]="body";k=4.;rest=z["distance"];m,d=build(z["x"],z["v"],z["t"],k,rest,dt);z=snap(m,d,k,rest)
            events.append(dict(type="repair",step=i,reason=why,pre=pre,post=z,before=before,after=dict(R=R,Q=Q,D=D,material=mat.copy(),owner=owner.copy())))
        maxE=max(maxE,abs(R+Q+D+z["K"]+z["U"]-R0-initial["K"]));minstock=min(minstock,*mat.values());minR=min(minR,R);prev=z
    return dict(id=id,dt=dt,initial=initial,initial_material=initmat,R0=R0,events=events,final=prev,R=R,Q=Q,D=D,material=mat,owner=owner,maxerr=maxerr,maxE=maxE,maxP=maxP,maxC=maxC,maxmass=maxmass,contacts=contacts,minstock=minstock,minR=minR)
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for id in ("repair","no-repair","no-precursor","low-energy","remote","tough","low-load"):
        for dt in (.001,.0005):print(json.dumps(case(id,dt),sort_keys=True,allow_nan=False))
