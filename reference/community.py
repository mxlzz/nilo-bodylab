"""B4 shared native scene, addressed bodies, explicit resource arbitration."""
import copy,math,itertools
from pathlib import Path
from body import legacy,need,canon,sha,fields,count,numeric,vec
from diverse import template,identifier
from persistent import seal,near
NS="bodylab.reference.community/5"
def sources():
    here=Path(__file__).resolve().parent
    return {n:sha((here/n).read_bytes()) for n in ("body.py","active.py","persistent.py","diverse.py","developing.py","community.py")}
def project(c,wear):
    fields(c,"schema dt instances donor priority development")
    need(type(c["schema"])==int and c["schema"]==1 and type(c["dt"])==float and c["dt"] in (.001,.0005) and type(wear)==bool,"schema/dt/wear")
    need(type(c["instances"])==list and 1<=len(c["instances"])<=2,"instance count")
    owners={};positions={};org=[];signs={}
    for b in c["instances"]:
        fields(b,"owner template origin_m sign velocity reserve_quanta")
        a=b["owner"];need(identifier(a) and a not in ("donor","environment") and a not in owners,"owner")
        t=template(b["template"]);vec(b["origin_m"],2);vec(b["velocity"],3);count(b["reserve_quanta"])
        sign=b["sign"];need(type(sign)==int and sign in (-1,1),"orientation")
        nodes=[]
        for n in t["nodes"]:
            k=a+n["id"];need(k not in positions and k not in ("donor","environment"),"namespace")
            p=[b["origin_m"][0]+sign*n["p"][0],b["origin_m"][1]+n["p"][1]]
            positions[k]=p;nodes.append(dict(id=k,p=p,role=n["role"]))
        o=dict(id=a,nodes=nodes,edges=[[a+u,a+v] for u,v in t["edges"]],links=[[a+u,a+v] for u,v in t["links"]],velocity=b["velocity"],E=b["reserve_quanta"])
        owners[a]=o;signs[a]=sign;org.append(o)
    need(type(c["priority"])==list and len(c["priority"])==len(owners) and set(c["priority"])==set(owners),"priority")
    d=c["donor"];fields(d,"position_m velocity stock_quanta");vec(d["position_m"],2);vec(d["velocity"],3);count(d["stock_quanta"]);positions["donor"]=d["position_m"]
    co=all(o["velocity"]==[.1,0,0] for o in org) and d["velocity"]==[.1,0,0]
    if co:
        need(all(any(d["position_m"]==[positions[o["id"]+"P"][0]+signs[o["id"]]*dist,positions[o["id"]+"P"][1]] for dist in (.5,1.5)) for o in org),"donor side")
    else:
        ordered=sorted(org,key=lambda o:positions[o["id"]+"P"][0])
        need(len(org)==2 and [o["velocity"] for o in ordered]==[[.5,0,0],[-.5,0,0]] and [signs[o["id"]] for o in ordered]==[1,-1] and d["velocity"]==[0,0,0] and d["stock_quanta"]==0 and not wear,"impact domain")
        left,right=[positions[o["id"]+"P"] for o in ordered]
        need(abs(right[0]-left[0]-.7)<=1e-12 and abs(right[1]-left[1]) in (0,1) and d["position_m"][0]>=right[0]+9.,"impact geometry")
        need(all(n["p"][1]==positions[o["id"]+"P"][1] for o in org for n in o["nodes"]),"axial impact")
    dev=c["development"];fields(dev,"enabled raw");need(type(dev["enabled"])==bool,"growth flag");raw=dev["raw"];raws=[]
    if raw is None:need(not dev["enabled"],"missing raw")
    else:
        need(co,"growth domain");fields(raw,"id owner anchor position_m velocity")
        k=raw["id"];owner=raw["owner"];need(identifier(k) and k not in positions and k not in owners and k!="environment","raw namespace");need(owner in owners,"raw owner")
        o=owners[owner];anchor=raw["anchor"];ns={n["id"]:n["p"] for n in o["nodes"]};need(anchor in ns,"raw anchor")
        p=ns[anchor];sign=signs[owner];need(sign*p[0]==min(sign*v[0] for v in ns.values()) and all(v[1]==p[1] for v in ns.values()),"rear anchor")
        vec(raw["position_m"],2);vec(raw["velocity"],3);need(raw["velocity"]==[.1,0,0] and any(raw["position_m"]==[p[0]-sign*gap,p[1]] for gap in (.5,1.5)),"raw placement")
        positions[k]=raw["position_m"];raws=[dict(id=k,p=positions[k],velocity=raw["velocity"])]
    need(all(math.dist(x,y)>=.5-1e-12 for x,y in itertools.combinations(positions.values(),2)),"initial overlap")
    return copy.deepcopy(dict(organisms=sorted(org,key=lambda o:o["id"]),raw=raws,donor=dict(p=d["position_m"],velocity=d["velocity"],x=d["stock_quanta"]),requests=[])),co,signs
def initial_recipe(c):
    return [dict(key=o["id"],members=[[n["id"],n["p"]] for n in sorted(o["nodes"],key=lambda n:n["id"])],velocity=o["velocity"]) for o in c["organisms"]]+[dict(key="raw:"+n["id"],members=[[n["id"],n["p"]]],velocity=n["velocity"]) for n in c["raw"]]+[dict(key="donor",members=[["donor",c["donor"]["p"]]],velocity=c["donor"]["velocity"])]
def check_recipe(config,c,r):
    hist=r["history"];need(type(hist)==list and len(hist)<=1,"growth count");initial=initial_recipe(c)
    if not hist:
        need(canon(r["recipe"])==canon(initial) and r["recipe_t"]==0. and r["loss"]==0.,"initial recipe");return []
    raw=config["development"]["raw"];need(config["development"]["enabled"] and raw is not None,"growth disabled");h=hist[0];fields(h,"step owner anchor raw")
    k=h["step"];dt=config["dt"];period=round(.02/dt);need(type(k)==int and 0<k<=r["step"] and k%period==0,"growth cursor")
    a=raw["owner"];need((h["owner"],h["anchor"],h["raw"])==(a,raw["anchor"],raw["id"]),"growth identity");t=k*dt;near(r["recipe_t"],t,1e-10);near(r["loss"],0.)
    p={n:xy for g in initial for n,xy in g["members"]};need(abs(math.dist(p[raw["anchor"]],p[raw["id"]])-.5)<=1e-12,"growth gap")
    expected=[(g["key"],sorted([n for n,_ in g["members"]]+([raw["id"]] if g["key"]==a else []))) for g in initial if g["key"]!="raw:"+raw["id"]]
    need(len(r["recipe"])==len(expected),"recipe count")
    for g,(key,ids) in zip(r["recipe"],expected):
        fields(g,"key members velocity");need(g["key"]==key and [n for n,_ in g["members"]]==ids,"recipe IDs");vec(g["velocity"],3)
        for x,y in zip(g["velocity"],(.1,0.,0.)):near(x,y)
        for n,xy in g["members"]:vec(xy,2);need(math.dist(xy,[p[n][0]+.1*t,p[n][1]])<=1e-8,"recipe geometry")
    return [dict(enabled=True,round=k//period,owner=a,anchor=raw["anchor"],raw=raw["id"])]
class SharedScene(legacy.Scene):
    def geometry(self,a,z):
        i=self.idx[a];di=self.idx["donor"];v=legacy.v
        pg={n:v.gap(self.m,self.d,n,"donor") for n,r in self.roles[a].items() if r=="port"}
        speeds={n:float(legacy.np.linalg.norm(legacy.point(z,i,n)-legacy.point(z,di,"donor"))) for n in pg}
        obs=dict(touch={n:bool(abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and speeds[n]<=1e-8) for n,g in pg.items()},reserve_J=.025*self.states[a]["E"])
        geo=dict(ports=pg,links=[dict(edge=[p,q],**v.gap(self.m,self.d,p,q)) for p,q in self.links[a]],relative_speed=speeds)
        return obs,geo
    def react(self):
        z=self.snap();events=[];v=legacy.v
        for a in self.priority:
            obs,geo=self.geometry(a,z);local=copy.deepcopy(self.states[a])|self.stock
            ev=v.react(local,self.roles[a],self.links[a],obs,geo,self.wear,v.choose(copy.deepcopy(obs),True))
            self.stock={k:local[k] for k in ("x","z","d")};self.states[a]={k:local[k] for k in ("nodes","E","Q")}
            events.append(dict(owner=a,obs=obs,geometry=geo,intake=ev["intake"],accepted=ev["accepted"],converts=ev["converts"],basal=ev["basal"],repairs=ev["repairs"]))
        return events
class Community:
    def __init__(self,config,wear=False,instrument=None):
        self._config=copy.deepcopy(config);self._native_config,self.co,self.signs=project(config,wear)
        self._scene=SharedScene(self._native_config,config["dt"]);self._setup(wear,instrument)
        self.paid={a:0 for a in self.signs};self.heat={a:0. for a in self.signs};self.action_status={a:None for a in self.signs}
    def _setup(self,wear,instrument):
        self._wear=wear;self._instrument=instrument;self._scene.wear=wear;self._scene.priority=self._config["priority"]
    @property
    def cursor(self):return self._scene.step
    def observe(self,a):
        s=self._scene;need(a in s.states,"observation owner");z=s.snap();obs,_=s.geometry(a,z);b=z["bodies"][s.idx[a]]
        th=b["angle"];x,y=b["V"];co,si=math.cos(th),math.sin(th)
        contact=any(a in (s.owners[u],s.owners[v]) and s.owners[u]!=s.owners[v] and s.owners[u] in s.states and s.owners[v] in s.states for e in z["contacts"] for u,v in [e["names"]])
        return dict(obs,velocity_body_m_s=[self.signs[a]*(co*x+si*y),-si*x+co*y],body_touch=contact)
    def _public(self):return {a:self.observe(a) for a in sorted(self.signs)}
    def _ledger(self):return {a:dict(paid=self.paid[a],actuator_heat_J=self.heat[a],external_work_J=0.,external_impulse_Ns=0.) for a in sorted(self.signs)}
    def _raw_external(self):
        raw=self._config["development"]["raw"];return raw is not None and self._scene.owners[raw["id"]]=="environment"
    def advance(self,commands=None):
        s=self._scene;commands={} if commands is None else commands
        need(type(commands)==dict and all(a in s.states and type(v)==int and v in (0,1) for a,v in commands.items()),"command owner/value")
        positive=[a for a,v in commands.items() if v==1];need(len(positive)<=1,"multiple positive commands")
        a=positive[0] if positive else None;pre=s.snap();pub=self._public()
        if a is not None:
            need(self.co and not self._raw_external(),"unincorporated raw or impact actuation")
            need(not any(any(o["touch"].values()) for k,o in pub.items() if k!=a),"another donor touching")
            need(sum(self.paid.values())==0,"one paid impulse domain")
        need(not any(s.d.qfrc_applied) and not any(s.d.xfrc_applied.flat),"unsettled force")
        constraint=s.d.qfrc_constraint.tolist();force=[0.]*len(s.d.qfrc_applied);event=None;reason=None;work=0.
        if a is not None:
            i=s.idx[a];j=s.idx["donor"];sign=self.signs[a];reserve=s.states[a]["E"];p=a+"P"
            if reserve<1:reason="reserve"
            elif not pub[a]["touch"][p] or math.dist([pre["pos"]["donor"][0]-pre["pos"][p][0],pre["pos"]["donor"][1]-pre["pos"][p][1]],[.5*sign,0.])>1e-8:reason="contact"
            else:
                reason="accepted";force[3*i]=-.1*sign/s.dt;force[3*j]=.1*sign/s.dt;s.states[a]["E"]-=1
        if reason=="accepted":
            s.d.qfrc_applied[:]=force
            try:s.advance()
            finally:s.d.qfrc_applied[:]=0.;legacy.mj.mj_forward(s.m,s.d)
            post=s.snap();work=sum(force[3*k]*s.dt*(pre["bodies"][k]["V"][0]+post["bodies"][k]["V"][0])/2 for k in (i,j))
            near(post["K"]-pre["K"],work);need(0<=work<=.025,"actuator energy");self.paid[a]+=1;self.heat[a]+=.025-work
        else:s.advance();post=s.snap()
        self.action_status={k:reason if k==a else None for k in self.signs}
        if a is not None:event=dict(owner=a,kind="push",reason=reason,pre=pre,post=post,reserve_pre=reserve,reserve_post=s.states[a]["E"],force_N=force,work_J=work)
        # Boundary forces belong to the completed mechanical step, before any growth rebuild (B3 contract).
        boundary_force=s.d.qfrc_applied.tolist();boundary_cartesian=s.d.xfrc_applied.tolist()
        ph=None;growth=None
        if s.step%round(.02/s.dt)==0:
            before=dict(states=copy.deepcopy(s.states),stock=copy.deepcopy(s.stock));events=s.react();ph=dict(pre=before,events=events,post=dict(states=copy.deepcopy(s.states),stock=copy.deepcopy(s.stock)))
            dev=self._config["development"];raw=dev["raw"]
            if dev["enabled"] and self._raw_external():
                a=raw["owner"];z=s.snap();req=dict(enabled=True,owner=a,anchor=raw["anchor"],raw=raw["id"])
                if math.dist(legacy.point(z,s.idx[a],raw["anchor"]),legacy.point(z,s.idx["raw:"+raw["id"]],raw["id"]))>1e-8:growth=dict(request=req,accepted=False,reason="relative-speed",pre=s.record(),post=s.record())
                else:growth=s.grow(req)
        need(not any(s.d.qfrc_applied) and not any(s.d.xfrc_applied.flat),"unsettled post-growth force")
        public=self._public()
        if self._instrument is not None:self._instrument(dict(record=s.record(),public=public,physiology=ph,action=event,growth=growth,ledger=self._ledger(),constraint_pre_N=constraint,boundary_force_N=boundary_force,boundary_cartesian_N=boundary_cartesian))
        return public
    def _validate(self):
        s=self._scene;c=self._native_config;r=s.record();z=r["physical"];initial=initial_recipe(c);check_recipe(self._config,c,r)
        need(not any(s.d.qfrc_applied) and not any(s.d.xfrc_applied.flat),"unsettled force")
        need(set(self.paid)==set(self.heat)==set(self.action_status)==set(s.states),"ledger owners")
        total_paid=sum(self.paid.values());need(total_paid in (0,1) and total_paid<=s.step,"paid count")
        units0=5*c["donor"]["x"]+sum(o["E"] for o in c["organisms"]);need(s.units()+total_paid==units0,"chemical balance")
        K0=sum(.5*len(g["members"])*g["velocity"][0]**2 for g in initial)
        P0=sum(len(g["members"])*g["velocity"][0] for g in initial);L0=-sum(sum(p[1] for _,p in g["members"])*g["velocity"][0] for g in initial)
        near(z["P"][0],P0);near(z["P"][1],0.);near(z["L"],L0)
        for a,st in s.states.items():
            need(type(self.paid[a])==int and self.paid[a] in (0,1),"paid owner")
            M=len(s.roles[a]);near(self.heat[a],(.025-.005*(1+1/M))*self.paid[a])
            need(self.action_status[a] in (None,"accepted","reserve","contact") and (self.action_status[a]!="accepted" or self.paid[a]==1),"receipt")
            for k,q in st["nodes"].items():
                f=s.roles[a][k] in ("port","converter");need(all(type(v)==int and v>=0 for v in q.values()) and q["fuel"]<=1 and q["integrity"]<=2 and q["integrity"]+q["precursor"]+q["waste"]==(4 if f else 0),"node inventory")
                if s.roles[a][k]=="inert":need(q["fuel"]==0,"inert fuel")
                if f and not self._wear:need(q["integrity"]==2 and q["precursor"]==2 and q["waste"]==0,"neutral wear")
        if self.co:
            need(not (self._raw_external() and total_paid),"raw impulse")
            near(.025*s.units()+z["K"]+sum(self.heat.values())+s.loss,.025*units0+K0)
            for k,i in s.idx.items():
                b=z["bodies"][i];v=.1
                if k in self.paid:v-=.1*self.signs[k]*self.paid[k]/len(s.roles[k])
                elif k=="donor":v+=.1*sum(self.signs[a]*n for a,n in self.paid.items())
                near(b["V"][0],v);near(b["V"][1],0);near(b["w"],0);near(b["angle"],0)
        else:need(total_paid==0 and not s.history,"impact ledger")
    def checkpoint(self):
        self._validate();return seal(dict(schema=NS,config=copy.deepcopy(self._config),wear=self._wear,sources=sources(),native=seal(self._scene.payload()),ledger=self._ledger(),receipt=copy.deepcopy(self.action_status)))
    @classmethod
    def restore(cls,config,obj,cursor,wear=False,instrument=None):
        try:
            c,co,signs=project(config,wear);count(cursor);fields(obj,"payload sha256");p=obj["payload"];need(obj["sha256"]==sha(canon(p)),"digest")
            fields(p,"schema config wear sources native ledger receipt");need(p["schema"]==NS and p["sources"]==sources() and canon(p["config"])==canon(config) and type(p["wear"])==bool and p["wear"]==wear,"binding")
            n=p["native"];fields(n,"payload sha256");need(n["sha256"]==sha(canon(n["payload"])),"native digest");r=n["payload"]["record"];need(type(r["step"])==int and r["step"]==cursor,"cursor")
            allowed=check_recipe(config,c,r);led=p["ledger"];need(set(led)==set(signs),"ledger owners")
            shadow=copy.deepcopy(n["payload"]);trusted=copy.deepcopy(c);trusted["requests"]=allowed;shadow["config_hash"]=legacy.digest(legacy.canon(trusted))
            for a,v in led.items():
                fields(v,"paid actuator_heat_J external_work_J external_impulse_Ns");need(type(v["paid"])==int and v["paid"] in (0,1) and v["external_work_J"]==v["external_impulse_Ns"]==0,"paid ledger");shadow["record"]["states"][a]["Q"]+=v["paid"]
            scene=legacy.Scene.restore(trusted,config["dt"],seal(shadow),cursor);scene.c=copy.deepcopy(c);scene.__class__=SharedScene
            self=cls.__new__(cls);self._config=copy.deepcopy(config);self._native_config=c;self.co=co;self.signs=signs;self._scene=scene;self._setup(wear,instrument)
            self.paid={a:v["paid"] for a,v in led.items()};self.heat={a:v["actuator_heat_J"] for a,v in led.items()};self.action_status=copy.deepcopy(p["receipt"])
            for a,v in self.paid.items():scene.states[a]["Q"]-=v;count(scene.states[a]["Q"])
            self._validate();need(canon(self.checkpoint())==canon(obj),"exact readback");return self
        except (KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
