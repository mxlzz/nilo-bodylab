"""K01 initial native scene and read-only observation; no historical fixture dispatch."""
import copy,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"T01-C01"))
from runtime import mj,v,canon,digest,vector,enc,point,inertia,cross
from bindings import initial_spec,require
def near(a,b,tol=1e-12):return bool(np.allclose(a,b,atol=tol,rtol=0))
def partition(recipe):
    flat=[n for g in recipe for n,_ in g["members"]];keys=[g["key"] for g in recipe]
    require(len(flat)==len(set(flat)) and len(keys)==len(set(keys)),"partition")
    return {n:g["key"] for g in recipe for n,_ in g["members"]}
def sites(m,d):
    ids=[mj.mj_name2id(m,mj.mjtObj.mjOBJ_SITE,k) for k in ("core_site","sat_site")]
    require(min(ids)>=0,"missing native sites")
    return [d.site_xpos[i].tolist() for i in ids]
class Scene:
    compile_count=0
    def __init__(self,inp,dt):
        z=initial_spec(inp,dt);self.input=z["input"];self.b=z["bindings"];self.priority=z["priority"];self.dt=dt
        self.recipe=z["recipe"];self.owners=z["owners"];self.roles=z["roles"];self.edges=z["edges"];self.links=z["links"];self.stock=z["stock"];self.mass=z["mass"]
        self.states={}
        for a in self.priority:
            ns=list(self.roles[a]);st=v.make_state(dict(x=0,E=z["reserve"][a],precursor=2),ns,self.roles[a]);self.states[a]={k:st[k] for k in ("nodes","E","Q")}
        self.step=0;self.recipe_t=0.;self.loss=0.;self.history=[]
        f=self.input["fixture"]["body"]["fracture"]
        self.f=dict(connected=True,rest=.85,precursor=f["precursor"],link=1,waste=0,bulk_units=49-f["precursor"],sink=0.,broken=None,history=[],rejections={},deficits=0)
        require(self.f["bulk_units"]>=0,"connector inventory")
        self.m,self.d=self.build(self.recipe,0.,self.f)
        self.idx={g["key"]:i for i,g in enumerate(self.recipe)}
        require(near(sum(q["M"] for q in self.snap()["bodies"]),self.mass),"initial mass")
        self.energy_initial=self.units()
    def build(self,recipe,t,f):
        part=partition(recipe);require(set(part)==set(self.owners),"material inventory")
        b=self.b;bs=[]
        for i,g in enumerate(recipe):
            C=np.mean([p for _,p in g["members"]],axis=0)
            geoms=''.join(f'<geom name="{n}" type="sphere" size=".25" mass="1" pos="{p[0]-C[0]} {p[1]-C[1]} 0" margin="1e-8"/>' for n,p in g["members"])
            site=''
            if g["key"]==b["core_group"]:
                ps={n:np.asarray(p,dtype=float) for n,p in g["members"]}
                u,w=b["core_anchor_members"];material=(ps[u]+ps[w])/2;off=material-C
                require(abs(off[0])<=1e-12,"nonaxial anchor")
                site=f'<site name="core_site" pos="{off[0]} {off[1]} 0" size=".01"/>'
            elif g["key"]==b["connector_group"]:
                require([n for n,_ in g["members"]]==[b["connector_member"]],"connector group")
                site='<site name="sat_site" size=".01"/>'
            bs.append(f'<body name="group{i}" pos="{C[0]} {C[1]} 0"><joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 1 0"/><joint type="hinge" axis="0 0 1"/>{geoms}{site}</body>')
        tendon=f'<tendon><spatial name="link" stiffness="4" springlength="{f["rest"]}" damping="0"><site site="core_site"/><site site="sat_site"/></spatial></tendon>' if f["connected"] else ''
        xml='<mujoco><compiler inertiafromgeom="true"/><option gravity="0 0 0" timestep=".001" integrator="Euler"/><worldbody>'+''.join(bs)+'</worldbody>'+tendon+'</mujoco>'
        type(self).compile_count+=1
        m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m)
        d.qvel[:]=np.array([g["velocity"] for g in recipe]).ravel();d.time=t
        m.opt.timestep=self.dt;m.geom_margin[:]=0.;m.geom_gap[:]=1e-8;m.geom_condim[:]=1;m.geom_friction[:]=0.;m.geom_solref[:]=[.02,1];m.geom_solimp[:]=[.9,.95,.001,.5,2]
        mj.mj_forward(m,d)
        p={n:q for g in recipe for n,q in g["members"]};u,w=b["core_anchor_members"]
        a,s=sites(m,d);material=(np.asarray(p[u])+np.asarray(p[w]))/2
        require(near(a,[*material,0.]) and near(s,[*p[b["connector_member"]],0.]),"material anchor placement")
        require(not m.ntendon or near(float(d.ten_length[0]),math.dist(a,s)),"native tendon length")
        return m,d
    def snap(self):return v.ref.snap(self.m,self.d)
    def part(self):return partition(self.recipe)
    def body_index(self,node):return self.idx[self.part()[node]]
    def units(self):return 4*(sum(n["fuel"] for s in self.states.values() for n in s["nodes"].values())+self.stock["x"])+self.stock["d"]+sum(s["E"]+s["Q"] for s in self.states.values())
    def mechanics(self):
        a,b=sites(self.m,self.d);D=math.dist(a,b);length=float(self.d.ten_length[0]) if self.m.ntendon else None
        require(length is None or near(length,D),"material tendon length")
        return dict(D=D,length=length,U=2*(length-self.f["rest"])**2 if length is not None else 0.,ntendon=int(self.m.ntendon),sites=[a,b],passive=self.d.qfrc_passive.tolist(),constraint=self.d.qfrc_constraint.tolist())
    def record(self):
        return copy.deepcopy(dict(step=self.step,recipe=self.recipe,recipe_t=self.recipe_t,topology=dict(owners=self.owners,roles=self.roles,edges=self.edges,links=self.links),states=self.states,stock=self.stock,loss=self.loss,history=self.history,physical=self.snap(),vector=enc(vector(self.m,self.d)),fracture=self.f,connector=self.mechanics()))
    def advance(self):
        mj.mj_step(self.m,self.d);mj.mj_forward(self.m,self.d);self.step+=1
        return self.snap()
    def observe(self,enabled):
        b=self.b;n=b["sensor_anchor"];i=self.body_index(n);body=i+1
        g=mj.mj_name2id(self.m,mj.mjtObj.mjOBJ_GEOM,n)
        require(g>=0 and int(self.m.geom_bodyid[g])==body,"sensor anchor")
        rot=self.d.xmat[body].reshape(3,3);axis=rot@np.array([*b["axis"],0.]);origin=self.d.geom_xpos[g]+.25*axis
        hit=np.full(1,-1,dtype=np.int32)
        raw=float(mj.mj_ray(self.m,self.d,origin,axis,None,True,body,hit,None))
        vel=self.d.qvel[3*i:3*i+2]
        public=dict(range_m=raw if enabled and 0<=raw<=b["sensor_range_m"] else None,velocity_body_m_s=(rot.T@np.r_[vel,0.])[:2].tolist(),reserve_J=.025*self.states[self.owners[n]]["E"])
        private=dict(origin=origin.tolist(),axis=axis.tolist(),raw=raw,hit=mj.mj_id2name(self.m,mj.mjtObj.mjOBJ_GEOM,int(hit[0])) if raw>=0 else None)
        return public,private
    def react(self,wear_owners=()):
        require(set(wear_owners)<=set(self.states),"wear owner")
        z=self.snap();events=[];d=self.b["donor"];di=self.body_index(d)
        for a in self.priority:
            roles=self.roles[a];links=self.links[a]
            pg={n:v.gap(self.m,self.d,n,d) for n,r in roles.items() if r=="port"}
            speeds={n:float(np.linalg.norm(point(z,self.body_index(n),n)-point(z,di,d))) for n in pg}
            obs=dict(touch={n:abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and speeds[n]<=1e-8 for n,g in pg.items()},reserve_J=.025*self.states[a]["E"])
            geo=dict(ports=pg,links=[dict(edge=[p,q],**v.gap(self.m,self.d,p,q)) for p,q in links],relative_speed=speeds)
            local=copy.deepcopy(self.states[a])|self.stock
            ev=v.react(local,roles,links,obs,geo,a in wear_owners,v.choose(copy.deepcopy(obs),True))
            self.stock={k:local[k] for k in ("x","z","d")};self.states[a]={k:local[k] for k in ("nodes","E","Q")}
            events.append(dict(owner=a,obs=obs,geometry=geo,intake=ev["intake"],accepted=ev["accepted"],converts=ev["converts"],basal=ev["basal"],repairs=ev["repairs"]))
        self.f["deficits"]+=sum(e["owner"]==self.b["core_owner"] and not e["basal"] for e in events)
        return events
