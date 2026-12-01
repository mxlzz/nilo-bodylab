import json,math,platform,importlib.metadata as md,importlib.util
from pathlib import Path
import numpy as np
import mujoco as mj
from controller import choose
spec=importlib.util.spec_from_file_location("g07",Path(__file__).resolve().parents[1]/"G07-A01"/"compiler.py")
g07=importlib.util.module_from_spec(spec);spec.loader.exec_module(g07)
def build(c,dt):
    p=([[-.25,0],[.25,0]] if c["shape"]=="line" else [[0,-.25],[0,.25]])
    graph={"nodes":[{"id":a,"p":pos,"m":1.,"r":.25} for a,pos in zip(("A","B"),p)],"edges":[{"a":"A","b":"B","kind":"rigid"}]}
    nodes,es,groups=g07.validate(graph)
    assert len(groups)==1
    C=sum(nodes[a]["m"]*np.array(nodes[a]["p"]) for a in groups[0])/sum(nodes[a]["m"] for a in groups[0])
    parts=[]
    for a in groups[0]:
        n=nodes[a];x,y=np.array(n["p"])-C
        parts.append(f'<geom name="{a}" type="sphere" pos="{x} {y} 0" size=".25" mass="1"/>')
    joints='<joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 1 0"/><joint type="hinge" axis="0 0 1"/>'
    organism=f'<body name="organism" pos="{C[0]} {C[1]} 0">'+joints+''.join(parts)+'</body>'
    reaction=f'<body name="reaction" pos="{c["reaction"]} 0 0">'+joints+'<geom name="reaction_geom" type="sphere" size=".25" mass="3"/></body>'
    walls=''
    for name,face in (("target",c["face"]),("occluder",c["obstacle"])):
        if face is not None:walls+=f'<geom name="{name}" type="box" pos="{face+.05} 0 0" size=".05 .5 .5"/>'
    xml=f'<mujoco><compiler inertiafromgeom="true"/><option gravity="0 0 0" timestep="{dt}" integrator="Euler"/><worldbody>{walls}{organism}{reaction}</worldbody></mujoco>'
    m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m);mj.mj_forward(m,d)
    return m,d
def snapshot(m,d):
    out=[]
    for b in (1,2):
        i=3*(b-1);M=float(m.body_mass[b]);I=float(np.sum(d.ximat[b].reshape(3,3)[2]**2*m.body_inertia[b]));v=d.qvel[i:i+2];C=d.xipos[b,:2];w=float(d.qvel[i+2]);P=M*v
        out.append(dict(M=M,I=I,C=C.tolist(),v=v.tolist(),w=w,K=.5*M*float(v@v)+.5*I*w*w,P=P.tolist(),L=float(C[0]*P[1]-C[1]*P[0]+I*w),angle=float(d.qpos[i+2])))
    pos={a:d.geom_xpos[mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,a),:2].tolist() for a in ("A","B")}
    return dict(t=float(d.time),bodies=out,pos=pos,K=sum(b["K"] for b in out),P=np.sum([b["P"] for b in out],axis=0).tolist(),L=sum(b["L"] for b in out),contacts=int(d.ncon))
def sense(m,d,c,R):
    g=mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,"B")
    rot=d.xmat[1].reshape(3,3);axis=rot[:,0].copy();origin=d.geom_xpos[g]+.25*axis
    geom=np.zeros(1,dtype=np.int32)
    z=float(mj.mj_ray(m,d,origin,axis,None,True,1,geom,None))
    value=z if c["sensor"] and 0<=z<=1 else None
    obs={"range_m":value,"velocity_body_m_s":(rot.T@np.r_[d.qvel[:2],0.])[:2].tolist(),"reserve_J":R}
    return obs,dict(origin=origin.tolist(),axis=axis.tolist(),raw=z,hit=mj.mj_id2name(m,mj.mjtObj.mjOBJ_GEOM,int(geom[0])) if z>=0 else None)
def case(case,dt):
    c=dict(shape="line",face=1.,obstacle=None,sensor=True,motor=True,R=.04,reaction=-2.,command=1.);c.update(case)
    m,d=build(c,dt);initial=snapshot(m,d);R=c["R"];Q=W=0.;obs0,ray0=sense(m,d,c,R)
    command=choose(json.loads(json.dumps(obs0)),c["command"])["command"]
    clipped=max(-1.,min(1.,command))
    distance=math.dist(initial["bodies"][0]["C"],initial["bodies"][1]["C"])
    why="disabled" if not c["motor"] else "no-command" if clipped==0 else "uncoupled" if distance>2.2 else "reserve" if R<.034 else None
    F=clipped if why is None else 0.
    maxerr=maxP=maxL=maxmass=maxforce=maxres=0.;maxdistance=distance;minR=R;contacts=0;prev=initial
    for i in range(round(.2/dt)):
        d.qfrc_applied[:]=[F,0,0,-F,0,0]
        maxforce=max(maxforce,abs(float(d.qfrc_applied[0]+d.qfrc_applied[3])))
        mj.mj_step(m,d);mj.mj_forward(m,d);z=snapshot(m,d)
        work=F*((z["bodies"][0]["C"][0]-prev["bodies"][0]["C"][0])-(z["bodies"][1]["C"][0]-prev["bodies"][1]["C"][0]));W+=work;R-=2*work;Q+=work
        t=(i+1)*dt
        for k,sign in ((0,1),(1,-1)):
            b=z["bodies"][k];M=(2,3)[k];a=sign*F/M
            x=initial["bodies"][k]["C"][0]+a*t*(t+dt)/2
            maxerr=max(maxerr,math.dist(b["C"],[x,0]),math.dist(b["v"],[a*t,0]),abs(b["w"]),abs(b["angle"]))
        maxP=max(maxP,math.hypot(*z["P"]));maxL=max(maxL,abs(z["L"]));maxmass=max(maxmass,abs(sum(b["M"] for b in z["bodies"])-5));maxres=max(maxres,abs(R+Q+z["K"]-c["R"]));maxdistance=max(maxdistance,math.dist(z["bodies"][0]["C"],z["bodies"][1]["C"]));minR=min(minR,R);contacts+=z["contacts"];prev=z
    obs1,ray1=sense(m,d,c,R)
    return dict(id=c["id"],dt=dt,config=c,initial=initial,final=prev,owner={"A":"body","B":"body","reaction":"env"},obs0=obs0,obs1=obs1,ray0=ray0,ray1=ray1,command=command,clipped=clipped,force=F,reason=why,work=W,R=R,Q=Q,residual=R+Q+prev["K"]-c["R"],maxerr=maxerr,maxP=maxP,maxL=maxL,maxmass=maxmass,maxforce=maxforce,maxres=maxres,maxdistance=maxdistance,minR=minR,contacts=contacts)
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for c in json.loads(Path(__file__).with_name("config.json").read_text()):
        for dt in (.001,.0005):print(json.dumps(case(c,dt),sort_keys=True,allow_nan=False))
