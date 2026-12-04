"""Isolated sensor and paired-actuator adapter; Scene unchanged."""
import copy,math,sys
from pathlib import Path
import numpy as np
import mujoco as mj
from probe_controller import choose
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"T01-C01"))
from runtime import Scene
def observe(s,enabled):
    b=s.idx["A"]+1;g=mj.mj_name2id(s.m,mj.mjtObj.mjOBJ_GEOM,"A1")
    rot=s.d.xmat[b].reshape(3,3);axis=rot[:,0].copy();origin=s.d.geom_xpos[g]+.25*axis
    gid=np.zeros(1,dtype=np.int32)
    raw=float(mj.mj_ray(s.m,s.d,origin,axis,None,True,b,gid,None))
    vel=s.d.qvel[3*s.idx["A"]:3*s.idx["A"]+2]
    obs=dict(range_m=raw if enabled and 0<=raw<=1 else None,velocity_body_m_s=(rot.T@np.r_[vel,0.])[:2].tolist(),reserve_J=.025*s.states["A"]["E"])
    return obs,dict(origin=origin.tolist(),axis=axis.tolist(),raw=raw,hit=mj.mj_id2name(s.m,mj.mjtObj.mjOBJ_GEOM,int(gid[0])) if raw>=0 else None)
class Adapter:
    def __init__(self,s,c):
        self.s=s;self.c=c;self.escrow=self.heat=self.work=0.
        self.obs0,self.ray0=observe(s,c["sensor"])
        self.request=choose(copy.deepcopy(self.obs0),c["command"]);self.clipped=max(-1.,min(1.,self.request))
        z=s.snap();a,b=[z["bodies"][s.idx[k]] for k in ("A","B")]
        self.reason="disabled" if not c["motor"] else "no-command" if self.clipped==0 else "uncoupled" if math.dist(a["C"],b["C"])>2.2 else "reserve" if s.states["A"]["E"]<4 else None
        self.force=self.clipped if self.reason is None else 0.
        if self.force:
            s.states["A"]["E"]-=4;self.escrow=.1
    def advance(self):
        s=self.s;ia,ib=[s.idx[k] for k in ("A","B")]
        prev=s.snap();s.d.qfrc_applied[:]=0.
        s.d.qfrc_applied[3*ia]=self.force;s.d.qfrc_applied[3*ib]=-self.force
        applied=s.d.qfrc_applied.tolist()
        z=s.advance()
        work=self.force*((z["bodies"][ia]["C"][0]-prev["bodies"][ia]["C"][0])-(z["bodies"][ib]["C"][0]-prev["bodies"][ib]["C"][0]))
        self.work+=work;self.escrow-=2*work;self.heat+=work
        if self.escrow<0:raise ValueError("escrow exhausted")
        return dict(z=z,applied=applied,work=work,escrow=self.escrow,heat=self.heat,E=s.states["A"]["E"])
    def settle(self):
        self.s.d.qfrc_applied[:]=0.
        self.heat+=self.escrow;self.escrow=0.
