"""Restricted joint adapter. Frozen E01 Scene remains the physical substrate."""
import copy, hashlib, json, math, sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"T01-E01"))
from fracture import Scene,canon,digest,mj
sys.path.insert(0,str(ROOT/"T01-F01"))
from probe_controller import choose

def envelope(p):
    return dict(payload=p,sha256=digest(canon(p)))

def source_hashes():
    names=("T01-J01/adapter.py","T01-J01/run.py","T01-J01/config.json","T01-F01/probe_controller.py","T01-F01/adapter.py")
    return {name:digest((ROOT/name).read_bytes()) for name in names}

def observe(s,enabled):
    i=s.idx["A"];b=i+1
    g=mj.mj_name2id(s.m,mj.mjtObj.mjOBJ_GEOM,"AP")
    if g<0 or int(s.m.geom_bodyid[g])!=b:raise ValueError("stable sensor anchor")
    rot=s.d.xmat[b].reshape(3,3)
    axis=rot[:,1].copy()
    origin=s.d.geom_xpos[g]+.25*axis
    gid=np.full(1,-1,dtype=np.int32)
    raw=float(mj.mj_ray(s.m,s.d,origin,axis,None,True,b,gid,None))
    vel=s.d.qvel[3*i:3*i+2]
    public=dict(range_m=raw if enabled and 0<=raw<=1 else None,velocity_body_m_s=(rot.T@np.r_[vel,0.])[:2].tolist(),reserve_J=.025*s.states["A"]["E"])
    private=dict(origin=origin.tolist(),axis=axis.tolist(),raw=raw,hit=mj.mj_id2name(s.m,mj.mjtObj.mjOBJ_GEOM,int(gid[0])) if raw>=0 else None)
    return public,private

def admission(c,s):
    if not c["motor"]:return "disabled"
    if c["command"]==0:return "no-command"
    if c["command"]!=1:raise ValueError("unsupported command")
    if not s.f["connected"] or s.owners.get("S")!="A":return "uncoupled"
    if s.states["A"]["E"]<4:return "reserve"
    return None

class Joint:
    def __init__(self,c,dt):
        self.c=copy.deepcopy(c);self.s=Scene(c["body"],dt)
        self.obs0,self.ray0=observe(self.s,c["sensor"])
        command=choose(copy.deepcopy(self.obs0),c["command"])
        if command!=c["command"]:raise ValueError("unexpected controller command")
        reason=admission(c,self.s);paid=4 if reason is None else 0
        self.a=dict(reason=reason,command=command,debit=paid,phase="active" if paid else "settled",escrow=.025*paid,heat=0.,work=0.)
        self.s.states["A"]["E"]-=paid

    def record(self):
        return dict(native=self.s.record(),actuator=copy.deepcopy(self.a))

    def settle(self):
        self.a["heat"]+=self.a["escrow"];self.a["escrow"]=0.;self.a["phase"]="settled"

    def advance(self):
        s=self.s;a=self.a
        if a["phase"]=="active" and (not s.f["connected"] or s.owners.get("S")!="A"):
            self.settle()
        f=1. if a["phase"]=="active" and s.step<round(.06/s.dt) else 0.
        ia,ib=s.idx["A"],s.idx[s.skey]
        old=s.mechanics()["D"] if f else None
        s.d.qfrc_applied[:]=0.
        if np.any(s.d.xfrc_applied):raise ValueError("unexpected external force")
        s.d.qfrc_applied[3*ia+1]=f;s.d.qfrc_applied[3*ib+1]=-f
        applied=s.d.qfrc_applied.tolist()
        s.advance()
        w=f*(s.mechanics()["D"]-old) if f else 0.
        if w<0 or a["escrow"]-2*w<0:raise ValueError("positive-work domain or escrow exhausted")
        a["work"]+=w;a["escrow"]-=2*w;a["heat"]+=w
        if a["phase"]=="active" and s.step==round(.06/s.dt):self.settle()
        if f:
            s.d.qfrc_applied[:]=0.
            mj.mj_forward(s.m,s.d)
        return dict(applied=applied,work=w,actuator=copy.deepcopy(a))

    def payload(self):
        if self.a["phase"]!="settled" or self.a["escrow"]!=0 or np.any(self.s.d.qfrc_applied) or np.any(self.s.d.xfrc_applied):raise ValueError("checkpoint requires settled pulse")
        return dict(schema=1,fixture_hash=digest(canon(self.c)),sources=source_hashes(),native=self.s.payload(),actuator=copy.deepcopy(self.a))

    @classmethod
    def restore(cls,c,dt,obj,step):
        try:
            if set(obj)!={"payload","sha256"} or digest(canon(obj["payload"]))!=obj["sha256"]:raise ValueError("digest")
            p=obj["payload"]
            if set(p)!={"schema","fixture_hash","sources","native","actuator"} or p["schema"]!=1 or p["fixture_hash"]!=digest(canon(c)) or p["sources"]!=source_hashes():raise ValueError("metadata")
            if step!=round(.2/dt):raise ValueError("checkpoint cursor")
            a=p["actuator"];probe=Scene(c["body"],dt);reason=admission(c,probe);paid=4 if reason is None else 0
            if set(a)!={"reason","command","debit","phase","escrow","heat","work"} or a["reason"]!=reason or a["command"]!=c["command"] or type(a["debit"])!=int or a["debit"]!=paid or a["phase"]!="settled":raise ValueError("actuator admission or phase")
            if any(type(a[k]) not in (int,float) or not math.isfinite(a[k]) or a[k]<0 for k in ("escrow","heat","work")) or a["escrow"]!=0 or abs(a["heat"]+a["work"]-.025*paid)>1e-8 or a["work"]>.0125*paid+1e-8:raise ValueError("actuator energy")
            if not paid and (a["work"]!=0 or a["heat"]!=0):raise ValueError("unpaid work")
            r=p["native"]["record"];state=r["states"]["A"]
            e0=next(o["E"] for o in c["body"]["organisms"] if o["id"]=="A")
            if any(type(state[k])!=int or state[k]<0 for k in ("E","Q")) or state["E"]+state["Q"]+paid!=e0:raise ValueError("actual reserve ledger")
            # Parent checks Q against its full fracture history and round count.
            # Temporary ledger-only view; no stepping or change of native vector.
            shadow=copy.deepcopy(p["native"]);shadow["record"]["states"]["A"]["E"]+=paid
            restored=Scene.restore(c["body"],dt,envelope(shadow),step)
            restored.states["A"]["E"]-=paid
            if np.any(restored.d.qfrc_applied) or np.any(restored.d.xfrc_applied):raise ValueError("checkpoint force")
            if restored.record()!=r or restored.payload()!=p["native"]:raise ValueError("actual native readback")
            j=cls.__new__(cls);j.c=copy.deepcopy(c);j.s=restored;j.a=copy.deepcopy(a)
            if j.payload()!=p:raise ValueError("wrapper readback")
            return j
        except (KeyError,TypeError,ValueError,OverflowError,IndexError) as e:
            raise ValueError("checkpoint rejected: "+str(e)) from e
