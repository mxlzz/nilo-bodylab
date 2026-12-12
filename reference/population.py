"""B5 fixed co-moving population profile. Shared native scene; no action policy."""
import base64,copy,itertools,math,platform,importlib.metadata as md
from pathlib import Path
from body import legacy,need,canon,sha,fields,count,vec
from diverse import template,identifier
from persistent import seal
np=legacy.np;mj=legacy.mj;v=legacy.v
NS="bodylab.reference.population/1"
def sources():
    here=Path(__file__).resolve().parent
    return {n:sha((here/n).read_bytes()) for n in ("body.py","active.py","persistent.py","diverse.py","population.py")}|legacy.fingerprints()
def project(c,wear):
    fields(c,"schema dt instances donors priority")
    need(type(c["schema"])==int and c["schema"]==1 and type(c["dt"])==float and c["dt"] in (.001,.0005) and type(wear)==bool,"schema/dt/wear")
    need(type(c["instances"])==list and 1<=len(c["instances"])<=128 and type(c["donors"])==list and 1<=len(c["donors"])<=64,"population size")
    owners={};roles={};links={};states={};stocks={};positions={};recipe=[];signs={}
    for b in sorted(c["instances"],key=lambda b:b["owner"]):
        fields(b,"owner template origin_m sign velocity reserve_quanta");a=b["owner"]
        need(identifier(a) and a!="environment" and a not in roles,"owner identity")
        t=template(b["template"]);vec(b["origin_m"],2);vec(b["velocity"],3);count(b["reserve_quanta"])
        sign=b["sign"];need(type(sign)==int and sign in (-1,1) and b["velocity"]==[.1,0,0],"co-moving orientation/velocity")
        signs[a]=sign;ns={}
        for n in sorted(t["nodes"],key=lambda n:n["id"]):
            k=a+n["id"];need(k not in positions,"node namespace")
            p=[b["origin_m"][0]+sign*n["p"][0],b["origin_m"][1]+n["p"][1]]
            positions[k]=p;ns[k]=n["role"];owners[k]=a
        roles[a]=ns;links[a]=sorted([[a+u,a+w] for u,w in t["links"]])
        st=v.make_state(dict(x=0,E=b["reserve_quanta"],precursor=2),list(ns),ns)
        states[a]={k:st[k] for k in ("nodes","E","Q")}
        recipe.append(dict(key=a,members=[[k,positions[k]] for k in ns],velocity=b["velocity"]))
    for d in sorted(c["donors"],key=lambda d:d["id"]):
        fields(d,"id position_m velocity stock_quanta");k=d["id"]
        need(identifier(k) and k!="environment" and k not in roles and k not in positions,"donor namespace")
        vec(d["position_m"],2);vec(d["velocity"],3);count(d["stock_quanta"]);need(d["velocity"]==[.1,0,0],"co-moving donor velocity")
        positions[k]=d["position_m"];owners[k]="environment";stocks[k]=dict(x=d["stock_quanta"],z=0,d=d["stock_quanta"])
        recipe.append(dict(key=k,members=[[k,positions[k]]],velocity=d["velocity"]))
    need(not set(roles)&set(positions),"owner/node namespace")
    p=c["priority"];need(type(p)==list and all(type(a)==str for a in p) and len(p)==len(roles) and set(p)==set(roles),"priority")
    need(all(math.dist(x,y)>=.5-1e-12 for x,y in itertools.combinations(positions.values(),2)),"initial overlap")
    for a in roles:
        need(sum(abs(math.dist(positions[a+"P"],positions[d])-.5)<=1e-8 for d in stocks)<=1,"ambiguous donor contact")
    return copy.deepcopy(dict(owners=owners,roles=roles,links=links,states=states,stocks=stocks,positions=positions,recipe=recipe,signs=signs))
class Population:
    def __init__(self,config,wear=False,instrument=None):
        try:self._init(config,wear,instrument)
        except (KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:raise ValueError("invalid config: "+str(e)) from e
    def _init(self,config,wear,instrument):
        self._config=copy.deepcopy(config);self._wear=wear;self._instrument=instrument;self._initial=project(config,wear)
        t=self._initial;self.states=copy.deepcopy(t["states"]);self.stocks=copy.deepcopy(t["stocks"]);self.cursor=0;self.dt=config["dt"]
        self.roles=t["roles"];self.links=t["links"];self.owners=t["owners"];self.signs=t["signs"];self.recipe=t["recipe"]
        self.m,self.d=legacy.Scene._build(self,self.recipe,0.)
        self.idx={g["key"]:i for i,g in enumerate(self.recipe)}
        self.gid={k:mj.mj_name2id(self.m,mj.mjtObj.mjOBJ_GEOM,k) for k in self.owners}
        self.donors=sorted(self.stocks);self.donor_gids=[self.gid[k] for k in self.donors]
        self.geom_owners={i:self.owners[k] for k,i in self.gid.items()}
    def _point_velocity(self,a,k):
        i=self.idx[a];vel=self.d.qvel[3*i:3*i+3];r=self.d.geom_xpos[self.gid[k],:2]-self.d.xipos[i+1,:2]
        return vel[:2]+vel[2]*np.array([-r[1],r[0]])
    def _donor(self,a):
        p=a+"P";pos=self.d.geom_xpos[self.gid[p]]
        # Candidate lookup from current native geometry, no owner assignment.
        ds=np.linalg.norm(self.d.geom_xpos[self.donor_gids]-pos,axis=1)
        eligible=[]
        for i in np.flatnonzero(np.abs(ds-.5)<=1e-8):
            k=self.donors[int(i)];g=v.gap(self.m,self.d,p,k)
            if abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and math.dist(self._point_velocity(a,p),self._point_velocity(k,k))<=1e-8:eligible.append(k)
        return eligible[0] if eligible else None
    def _touching_bodies(self):
        touching=set()
        for c in self.d.contact[:self.d.ncon]:
            a,b=(self.geom_owners[int(i)] for i in (c.geom1,c.geom2))
            if a!=b and a in self.states and b in self.states:touching.update((a,b))
        return touching
    def observe(self,a):
        need(a in self.states,"observation owner");return self._observation(a,self._touching_bodies())
    def _observation(self,a,touching):
        i=self.idx[a];x,y,w=self.d.qvel[3*i:3*i+3];th=self.d.qpos[3*i+2];co,si=math.cos(th),math.sin(th)
        return dict(reserve_J=.025*self.states[a]["E"],touch={a+"P":self._donor(a) is not None},velocity_body_m_s=[self.signs[a]*(co*x+si*y),-si*x+co*y],body_touch=a in touching)
    def observe_all(self):
        touching=self._touching_bodies()
        return {a:self._observation(a,touching) for a in self.states}
    def _react(self):
        events=[]
        for a in self._config["priority"]:
            donor=self._donor(a);obs=dict(touch={a+"P":donor is not None},reserve_J=.025*self.states[a]["E"])
            geo=dict(links=[dict(edge=[p,q],**v.gap(self.m,self.d,p,q)) for p,q in self.links[a]])
            local=copy.deepcopy(self.states[a])|(self.stocks[donor] if donor is not None else dict(x=0,z=0,d=0))
            ev=v.react(local,self.roles[a],self.links[a],obs,geo,self._wear,v.choose(copy.deepcopy(obs),True))
            self.states[a]={k:local[k] for k in ("nodes","E","Q")}
            if donor is not None:self.stocks[donor]={k:local[k] for k in ("x","z","d")}
            if self._instrument is not None:events.append(dict(owner=a,donor=donor,obs=obs,geometry=geo,intake=ev["intake"],accepted=ev["accepted"],converts=ev["converts"],basal=ev["basal"],repairs=ev["repairs"]))
        return events
    def advance(self,commands=None):
        need(commands is None or (type(commands)==dict and all(a in self.states and type(x)==int and x==0 for a,x in commands.items())),"fixed population commands")
        mj.mj_step(self.m,self.d);mj.mj_forward(self.m,self.d);self.cursor+=1
        if self.cursor%round(.02/self.dt)==0:
            events=self._react()
            if self._instrument is not None:self._instrument(dict(cursor=self.cursor,events=events,physical=v.ref.snap(self.m,self.d),states=copy.deepcopy(self.states),stocks=copy.deepcopy(self.stocks),public=self.observe_all()))
    def _validate(self):
        t=self._initial;count(self.cursor)
        need(set(self.states)==set(t["states"]) and set(self.stocks)==set(t["stocks"]),"state identities")
        for k,st in self.stocks.items():
            fields(st,"x z d");[count(x) for x in st.values()];need(st["x"]==st["d"] and st["x"]+st["z"]==t["stocks"][k]["x"],"stock inventory")
        for a,st in self.states.items():
            fields(st,"nodes E Q");count(st["E"]);count(st["Q"]);need(set(st["nodes"])==set(self.roles[a]),"nodes")
            for k,n in st["nodes"].items():
                fields(n,"fuel integrity precursor waste");[count(x) for x in n.values()]
                old=t["states"][a]["nodes"][k];need(n["fuel"]<=1 and n["integrity"]<=2 and n["integrity"]+n["precursor"]+n["waste"]==old["integrity"]+old["precursor"],"material inventory")
                need(self.roles[a][k]!="inert" or n["fuel"]==0,"inert fuel")
                if not self._wear:need(all(n[x]==old[x] for x in ("integrity","precursor","waste")),"neutral wear")
        def units(states,stocks):
            return 4*(sum(n["fuel"] for st in states.values() for n in st["nodes"].values())+sum(x["x"] for x in stocks.values()))+sum(x["d"] for x in stocks.values())+sum(st["E"]+st["Q"] for st in states.values())
        need(units(self.states,self.stocks)==units(t["states"],t["stocks"]),"chemical balance")
        z=v.ref.snap(self.m,self.d);need(abs(z["t"]-self.cursor*self.dt)<=1e-10,"native time")
        need(np.isfinite(legacy.vector(self.m,self.d)).all() and not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"finite settled state")
        need(all(math.dist(p,[t["positions"][k][0]+.1*z["t"],t["positions"][k][1]])<=1e-8 for k,p in z["pos"].items()),"fixed position")
        need(all(math.dist(b["V"],[.1,0])<=1e-9 and abs(b["w"])<=1e-9 and abs(b["angle"])<=1e-9 for b in z["bodies"]),"fixed velocity")
        return z
    def _metadata(self):
        return dict(schema=NS,config=self._config,wear=self._wear,sources=sources(),core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version(),machine=platform.machine(),mask=int(legacy.MASK),size=mj.mj_stateSize(self.m,legacy.MASK))
    def checkpoint(self):
        z=self._validate()
        return seal(dict(self._metadata(),cursor=self.cursor,owners=self.owners,recipe=self.recipe,states=self.states,stocks=self.stocks,physical=z,vector=legacy.enc(legacy.vector(self.m,self.d))))
    @classmethod
    def restore(cls,config,obj,cursor,wear=False,instrument=None):
        try:
            fields(obj,"payload sha256");p=obj["payload"];need(obj["sha256"]==sha(canon(p)),"digest");count(cursor)
            need(type(p["cursor"])==int and p["cursor"]==cursor,"cursor")
            s=cls(config,wear,instrument);meta=s._metadata()
            need(set(p)==set(meta)|{"cursor","owners","recipe","states","stocks","physical","vector"} and all(canon(p[k])==canon(x) for k,x in meta.items()),"binding")
            need(canon(p["owners"])==canon(s.owners) and canon(p["recipe"])==canon(s.recipe),"topology")
            raw=base64.b64decode(p["vector"],validate=True);need(len(raw)==8*meta["size"],"vector length")
            arr=np.frombuffer(raw,dtype="<f8").astype(np.float64);need(np.isfinite(arr).all(),"vector finite")
            s.states=copy.deepcopy(p["states"]);s.stocks=copy.deepcopy(p["stocks"]);s.cursor=cursor
            mj.mj_setState(s.m,s.d,arr,legacy.MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,legacy.MASK)
            need(canon(s.checkpoint())==canon(obj),"exact readback");return s
        except (KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
