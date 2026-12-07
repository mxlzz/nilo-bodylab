"""Strict K01 checkpoint schema. Replay ledger witnesses, never mechanical steps."""
import base64,copy,itertools,json,math,platform,importlib.metadata as md
from pathlib import Path
import numpy as np
from driver import Joint as Base,MASK,new_history,validate_operations
from scene import near,canon,digest,vector,enc,point,mj,v,partition
from bindings import require,fields,finite,nonneg,vec
from transactions import INERT
ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
def exact(a,b):return canon(a)==canon(b)
def norm(a):return json.loads(canon(a))
def envelope(p):return dict(payload=p,sha256=digest(canon(p)))
def sources():
    paths=[HERE/n for n in ("bindings.py","scene.py","transactions.py","driver.py","checkpoint.py")]
    paths += [ROOT/n for n in ("T01-C01/runtime.py","V01-A01a/run.py","V01-A01a/controller.py","D01-A01/run.py","G07-A01/compiler.py","T01-F01/probe_controller.py","U3-C01/requirements.txt")]
    return {str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in paths}
def meta(inp,dt,ops):
    return dict(schema=5,input_hash=digest(canon(inp)),operations_hash=digest(canon(ops)),dt=dt,sources=sources(),core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version(),machine=platform.machine(),mask=int(MASK))
def cuts(dt,ops):
    return [round(t/dt) for t in ((.49,.68,.76) if ops["exchange"] is not None else (.49,))]
def anchor_offset(s):
    i=mj.mj_name2id(s.m,mj.mjtObj.mjOBJ_SITE,"core_site");require(i>=0,"material site")
    return s.m.site_pos[i].tolist()
def event_witness(e):
    return {k:copy.deepcopy(e[k]) for k in ("kind","step","reason","loss","joined","debit","accepted","request") if k in e}|{k:copy.deepcopy(e[k]) for k in ("pre","post") if k in e}
class Joint(Base):
    def __init__(self,inp,dt,ops):
        super().__init__(inp,dt,ops)
        self.w=dict(rounds=[],topology=[],motion=[],boundary=None)
    def advance_transaction(self):
        row=super().advance_transaction();s=self.s;b=s.b;act=row["actuation"]
        if s.step<=self.at("remodel_end"):
            self.w["motion"].append(dict(step=s.step,pulse=act["pulse"]["work"] if act["pulse"] is not None else 0.,history_force=act["history_force"],paid_force=act["paid_force"],external=act["history_work"],internal=act["internal_work"],distance=float(row["pre"]["physical"]["pos"][b["plastic_member"]][1]-row["pre"]["physical"]["pos"][b["port"]][1])))
        if row["physiology"] is not None:
            self.w["rounds"].append(dict(step=s.step,pre=row["pre"],events=row["physiology"],after=row["after_react"]))
        for e in row["fracture"]:
            if e.get("reason") is None:self.w["topology"].append(event_witness(e))
        for e in row["growth"]:
            self.w["topology"].append(dict(kind="growth",step=s.step,**event_witness(e)))
        for e in row["remodel"]:
            if e["kind"]!="gate":self.w["topology"].append(dict(step=s.step,**event_witness(e)))
        if row["boundary"] is not None:self.w["boundary"]=copy.deepcopy(row["boundary"])
        return row
    def payload(self):
        s=self.s
        require(s.step in cuts(self.dt,self.ops) and self.a["phase"]=="settled" and self.a["escrow"]==0 and not np.any(s.d.xfrc_applied) and np.array_equal(s.d.qfrc_applied,self.boundary_force()),"checkpoint phase/force")
        return norm(meta(self.input,self.dt,self.ops)|dict(size=mj.mj_stateSize(s.m,MASK),record=self.record(),anchor_offset=anchor_offset(s),witness=self.w))
    def checkpoint(self):return envelope(self.payload())
    @classmethod
    def restore(cls,inp,dt,ops,obj,step):
        try:
            return cls._restore(inp,dt,ops,obj,step)
        except (KeyError,TypeError,ValueError,OverflowError,IndexError,AttributeError) as e:
            raise ValueError("checkpoint rejected: "+str(e)) from e
    @classmethod
    def _restore(cls,inp,dt,ops,obj,step):
        ops=validate_operations(inp,dt,ops)
        fields(obj,"payload sha256");p=obj["payload"];require(digest(canon(p))==obj["sha256"],"digest")
        fixed=meta(inp,dt,ops)
        require(set(p)==set(fixed)|{"size","record","anchor_offset","witness"} and all(exact(p[k],val) for k,val in fixed.items()),"metadata")
        require(type(step)==int and step in cuts(dt,ops),"cut")
        j=cls(inp,dt,ops);s=j.s;b=s.b;a=b["core_owner"];r=p["record"];n=r["native"];f=n["fracture"];m=r["remodel"];act=r["actuator"];w=p["witness"]
        fields(r,"native actuator remodel exchange");require(set(n)==set(s.record()) and set(f)==set(s.f) and set(m)==set(new_history()),"record schema")
        fields(w,"rounds topology motion boundary")
        require(type(n["step"])==int and n["step"]==step and near(n["physical"]["t"],step*dt,1e-10) and finite(n["recipe_t"]) and 0<=n["recipe_t"]<=n["physical"]["t"],"clock")
        fields(act,"reason command debit phase escrow heat work")
        require(act["reason"] is None and act["command"]==1 and type(act["debit"])==int and act["debit"]==4 and act["phase"]=="settled" and act["escrow"]==0 and all(finite(act[k]) and act[k]>=0 for k in ("work","heat")) and near(act["heat"]+act["work"],.1,1e-8) and act["work"]<=.05+1e-8,"pulse ledger")
        # The witness is bounded by cursor and checked against the immutable schedule.
        start=j.at("history_start");gate=j.at("history_end");end=j.at("remodel_end");exstep=j.at("exchange");period=j.at("physiology_period");gt=j.at("growth")
        motion=w["motion"];require(type(motion)==list and len(motion)==min(step,end),"motion count")
        work=external=internal=impulse=Hsum=0.;D0=None;Dend=None;H=None
        for i,q in enumerate(motion,1):
            fields(q,"step pulse history_force paid_force external internal distance")
            require(type(q["step"])==int and q["step"]==i and all(finite(q[k]) for k in q if k!="step") and q["distance"]>=.5-1e-8,"motion witness")
            h=4.*inp["fixture"]["plastic"]["h"]*(1,-1,-1,1)[(i-1-start)//round(.05/dt)] if start<i<=gate else 0.
            paid=math.copysign(1.,m["H"]) if gate<i<=end and m["decision"]=="accepted" else 0.
            require(q["history_force"]==h and q["paid_force"]==paid and (h or q["external"]==0) and (paid or q["internal"]==0) and q["pulse"]>=0 and (i<=j.at("pulse_end") or q["pulse"]==0),"motion force/work schedule")
            work+=q["pulse"];external+=q["external"];internal+=q["internal"];impulse+=h*dt
            if i==start:D0=q["distance"]
            if start<i<=gate:Hsum+=dt*(q["distance"]-D0)
            if i==gate:Dend=q["distance"];H=Hsum-dt*(gate-start+1)/2*(Dend-D0)
        require(near(work,act["work"]) and near(external,m["history_work"]) and near(internal,m["internal_work"]) and near(impulse,m["impulse"]) and near(Hsum,m["Hsum"]) and near(D0,m["D0"]) and near(Dend,m["Dend"]) and near(H,m["H"]),"motion ledger")
        require(near(external,1.6*dt*inp["fixture"]["plastic"]["h"]**2,1e-8) and abs(impulse)<=1e-10,"external history balance")
        g=m["gate"];fields(g,"y ys yt v w vt rest E connected")
        require(all(finite(g[k]) for k in ("y","ys","yt","v","w","vt","rest")) and nonneg(g["E"]) and type(g["connected"])==bool and near(g["yt"]-g["y"],Dend),"gate witness")
        plastic=inp["fixture"]["plastic"];signal=0. if plastic["ablated"] else H
        why="fixed" if not plastic["enabled"] else "signal" if abs(signal)<.0004 else "reserve" if g["E"]<4 else "accepted"
        debit=4*int(why=="accepted");locked=step>=end or not debit
        require(m["decision"]==why and m["phase"]==("settled" if step>=end else "paid" if debit else "locked"),"remodel decision/phase")
        require(all(finite(m[k]) for k in ("heat","escrow","fixture_loss","release_loss","relock_loss")) and min(m[k] for k in ("fixture_loss","release_loss","relock_loss"))>=-1e-12,"remodel loss")
        me=[dict(kind="history-lock",step=gate,loss=m["fixture_loss"])]
        if debit:
            me.append(dict(kind="paid-release",step=gate,loss=m["release_loss"]))
            require(abs(m["release_loss"])<=1e-12,"release loss")
            if step<end:require(near(m["heat"],.02) and m["escrow"]>=.02-1e-12 and near(m["escrow"]+internal,.08,1e-8) and m["relock_loss"]==0,"active escrow")
            else:
                me.append(dict(kind="paid-lock",step=end,loss=m["relock_loss"]))
                require(m["escrow"]==0 and near(m["heat"]+internal-m["relock_loss"],.1,1e-8),"settled escrow")
        else:require(all(m[k]==0 for k in ("heat","escrow","internal_work","release_loss","relock_loss")),"unpaid remodel")
        require(exact(me,m["events"]),"remodel history")
        # Reconstruct the material partition and chemical state from initial
        # declarations, observed round witnesses and admitted topology events.
        owners=copy.deepcopy(s.owners);roles=copy.deepcopy(s.roles);edges=copy.deepcopy(s.edges);links=copy.deepcopy(s.links);states=copy.deepcopy(s.states);stock=copy.deepcopy(s.stock)
        recipe=copy.deepcopy(s.recipe);part=partition(recipe);expected_recipe=recipe;expected_recipe_t=0.
        conn=copy.deepcopy(s.f);growth=[];loss=0.;rounds=w["rounds"];top=w["topology"];ri=ti=0;deficits=0
        require(type(rounds)==list and len(rounds)==step//period and type(top)==list and len(top)<=12,"witness bounds")
        def check_ledger(row):
            require(exact(row["states"],states) and exact(row["stock"],stock) and exact(row["topology"],dict(owners=owners,roles=roles,edges=edges,links=links)) and partition(row["recipe"])==part,"witness ledger/partition")
        def record_step(row,i):
            require(row["step"]==i and near(row["physical"]["t"],i*dt,1e-10),"witness time")
        def membership(recipe):
            return {g["key"]:[n for n,_ in g["members"]] for g in recipe}
        def txcheck(e,i):
            nonlocal expected_recipe,expected_recipe_t
            before=e["pre"];after=e["post"];record_step(before,i);record_step(after,i)
            z=before["physical"];zz=after["physical"]
            require(set(z["pos"])==set(zz["pos"])==set(owners) and all(near(z["pos"][k],zz["pos"][k]) for k in owners) and near(z["P"],zz["P"]) and near(z["L"],zz["L"]) and near(before["connector"]["sites"],after["connector"]["sites"]),"witness material/momentum/anchor")
            require(near(sum(b["M"] for b in zz["bodies"]),s.mass) and near(after["recipe_t"],i*dt,1e-10),"witness rebuild")
            expected_recipe=copy.deepcopy(after["recipe"]);expected_recipe_t=after["recipe_t"]
        for i in range(1,step+1):
            if i%period==0:
                q=rounds[ri];ri+=1;fields(q,"step pre events after");require(q["step"]==i,"round cursor")
                pre=q["pre"];after=q["after"];record_step(pre,i);record_step(after,i);check_ledger(pre)
                z=pre["physical"];idx={x["key"]:k for k,x in enumerate(pre["recipe"])};carrier=b["donor"];di=idx[part[carrier]]
                require([e["owner"] for e in q["events"]]==s.priority,"physiology priority")
                for e in q["events"]:
                    owner=e["owner"];rr=roles[owner];ll=links[owner];geo=e["geometry"];obs=e["obs"]
                    require(set(geo["ports"])=={n for n,r in rr.items() if r=="port"} and [x["edge"] for x in geo["links"]]==ll,"round geometry binding")
                    touch={}
                    for port_id,gap in geo["ports"].items():
                        gap0=math.dist(z["pos"][port_id],z["pos"][carrier])-.5
                        speed=float(np.linalg.norm(point(z,idx[part[port_id]],port_id)-point(z,di,carrier)))
                        require(near(gap0,gap["geometric"],1e-8) and near(speed,geo["relative_speed"][port_id],1e-8) and finite(gap["native"]),"round contact geometry")
                        if abs(gap0)<=1e-8:require(abs(gap["native"])<=1e-8,"round native contact")
                        touch[port_id]=abs(gap["native"])<=1e-8 and abs(gap["geometric"])<=1e-8 and speed<=1e-8
                    for edge in geo["links"]:
                        x,y=edge["edge"];require(near(edge["geometric"],math.dist(z["pos"][x],z["pos"][y])-.5,1e-8) and abs(edge["native"])<=1e-8,"round link geometry")
                    require(exact(obs,dict(touch=touch,reserve_J=.025*states[owner]["E"])),"round observation")
                    local=copy.deepcopy(states[owner])|stock
                    ev=v.react(local,rr,ll,obs,geo,i>exstep and owner in ops["wear_owners"],True)
                    require(all(exact(e[k],ev[k]) for k in ("intake","accepted","converts","basal","repairs")),"reaction witness")
                    states[owner]={k:local[k] for k in ("nodes","E","Q")};stock={k:local[k] for k in ("x","z","d")}
                    if owner==a and not ev["basal"]:deficits+=1
                check_ledger(after);require(exact(pre["vector"],after["vector"]) and exact(pre["physical"],after["physical"]),"reaction mechanical mutation")
            while ti<len(top) and top[ti]["step"]==i:
                e=top[ti];ti+=1;kind=e["kind"];pre=e["pre"];post=e["post"];check_ledger(pre)
                if kind=="growth":
                    require(i==gt and exact(e["request"],inp["fixture"]["growth"]),"growth witness")
                    if e["accepted"]:
                        require(e["request"]["enabled"] and owners[b["growth_raw"]]=="environment" and states[a]["E"]>=2,"growth admission")
                        x=b["growth_raw"];owners[x]=a;roles[a][x]="inert";states[a]["nodes"][x]=copy.deepcopy(INERT);edges[a].append([b["port"],x]);part[x]=b["core_group"]
                        states[a]["E"]-=2;states[a]["Q"]+=2;growth.append(dict(step=i,owner=a,anchor=b["port"],raw=x));loss+=e["loss"]
                        require(near(e["loss"],pre["physical"]["K"]-post["physical"]["K"]) and e["loss"]>=-1e-12,"growth loss");txcheck(e,i)
                    else:require(not e["request"]["enabled"] and exact(pre,post),"growth rejection")
                elif kind in ("fracture","repair"):
                    hist=post["fracture"]["history"][-1];x=b["connector_member"];D=pre["connector"]["D"]
                    if kind=="fracture":
                        require(conn["connected"] and pre["connector"]["U"]>=inp["fixture"]["body"]["fracture"]["threshold"] and near(hist["energy"],pre["connector"]["U"]) and hist["rest"]==conn["rest"],"fracture witness")
                        conn.update(connected=False,broken=i,link=0,waste=conn["waste"]+1,sink=conn["sink"]+hist["energy"])
                        owners[x]="environment";roles[a].pop(x);states[a]["nodes"].pop(x)
                    else:
                        require(not conn["connected"] and conn["broken"] is not None and i-conn["broken"]>=period and .5<=D<=.96 and conn["precursor"]>=1 and states[a]["E"]>=2 and near(hist["rest"],D) and hist["energy"]==.05,"repair witness")
                        conn.update(connected=True,rest=D,precursor=conn["precursor"]-1,link=1);owners[x]=a;roles[a][x]="inert";states[a]["nodes"][x]=copy.deepcopy(INERT);states[a]["E"]-=2;states[a]["Q"]+=2
                    require(hist["step"]==i and hist["kind"]==kind and near(pre["physical"]["K"],post["physical"]["K"]) and near(post["connector"]["U"],0.),"connector rebuild")
                    conn["history"].append(hist);txcheck(e,i)
                elif kind in ("history-lock","paid-release","paid-lock"):
                    expected=next(x for x in me if x["kind"]==kind);require(expected["step"]==i and near(expected["loss"],e["loss"]) and near(e["loss"],pre["physical"]["K"]-post["physical"]["K"]),"latch witness")
                    t=b["plastic_member"]
                    if kind=="history-lock":
                        require(states[a]["E"]==g["E"] and conn["connected"]==g["connected"] and near(conn["rest"],g["rest"]) and part[t]==b["plastic_group"],"gate ledger")
                        z=pre["physical"];idx={q["key"]:k for k,q in enumerate(pre["recipe"])}
                        actual=dict(y=z["pos"][b["port"]][1],ys=z["pos"][b["connector_member"]][1],yt=z["pos"][t][1],v=z["bodies"][idx[b["core_group"]]]["V"][1],w=z["bodies"][idx[b["connector_group"]]]["V"][1],vt=z["bodies"][idx[b["plastic_group"]]]["V"][1])
                        require(all(near(g[k],val) for k,val in actual.items()),"gate physical witness")
                    if kind=="paid-release":
                        require(debit==4 and states[a]["E"]>=4 and part[t]==b["core_group"] and e["debit"]==4,"release debit")
                        states[a]["E"]-=4;part[t]=b["plastic_group"]
                    else:
                        require(part[t]==b["plastic_group"] and e["debit"]==0,"lock binding");part[t]=b["core_group"]
                    txcheck(e,i)
                else:raise ValueError("unknown transaction")
                check_ledger(post)
        require(ri==len(rounds) and ti==len(top),"ordered witness cursor")
        require([q["kind"] for q in top if q["kind"] in ("history-lock","paid-release","paid-lock")]==[q["kind"] for q in me] and sum(q["kind"]=="growth" for q in top)==1,"transaction coverage")
        require(bool(growth)==inp["fixture"]["growth"]["enabled"] and exact(growth,n["history"]) and near(loss,n["loss"]),"growth ledger")
        require(all(exact(f[k],conn[k]) for k in ("connected","rest","precursor","link","waste","bulk_units","sink","broken","history")) and f["deficits"]==deficits,"connector ledger")
        require(type(f["rejections"])==dict and all(k in ("reach","precursor","reserve") and nonneg(x) and x>0 for k,x in f["rejections"].items()),"diagnostic rejections")
        check_ledger(n);require(part[b["plastic_member"]]==(b["core_group"] if locked else b["plastic_group"]),"final latch partition")
        require(exact(n["recipe"],expected_recipe) and near(n["recipe_t"],expected_recipe_t,1e-10),"current recipe witness")
        # Verify all groups, rigid material geometry and finite coordinates.
        for q in n["recipe"]:
            fields(q,"key members velocity");require(vec(q["velocity"],3) and abs(q["velocity"][0])<=1e-10 and abs(q["velocity"][2])<=1e-10 and all(vec(x,2) for _,x in q["members"]),"recipe finite/axial")
        pos={k:x for q in n["recipe"] for k,x in q["members"]}
        require(all(math.dist(x,y)>=.5-1e-8 for x,y in itertools.combinations(pos.values(),2)),"recipe overlap")
        require(near(np.subtract(pos[b["port"]],pos[b["converter"]]),[0.,.5],1e-8) and (not growth or near(np.subtract(pos[b["growth_raw"]],pos[b["port"]]),[0.,.5],1e-8)),"material anchor geometry")
        initial={k:x for q in recipe for k,x in q["members"]}
        require(all(near(pos[k],initial[k],1e-8) for k,o in owners.items() if o==b["competitor"] or k==b["donor"]),"stationary recipe geometry")
        ex=r["exchange"];bw=w["boundary"]
        if step<exstep:require(ex is None and bw is None,"early exchange")
        else:
            require(ops["exchange"] is not None and bw is not None and exact(bw["exchange"],ex) and exact(ex["request"],ops["exchange"]) and ex["step"]==exstep,"exchange witness")
            pre=bw["pre"]["native"];post=bw["post"]["native"];record_step(pre,exstep);record_step(post,exstep)
            z=pre["physical"];zz=post["physical"];carrier=b["donor"];idx={q["key"]:k for k,q in enumerate(pre["recipe"])};di=idx[partition(pre["recipe"])[carrier]]
            require(exact(pre["states"],post["states"]) and exact(pre["stock"],post["stock"]) and exact(ex["stock"],pre["stock"]) and all(near(z["pos"][k],zz["pos"][k]) for k in z["pos"] if k!=carrier),"carrier-only boundary")
            old=z["bodies"][di];new=zz["bodies"][di]
            require(exact(ex["outgoing"],dict(position=z["pos"][carrier],body=old)) and exact(ex["incoming"],dict(position=zz["pos"][carrier],body=new)) and near(ex["dP"],np.subtract(new["P"],old["P"])) and near(ex["dL"],new["L"]-old["L"]) and near(ex["dK"],new["K"]-old["K"]),"boundary delta")
            require(near(zz["pos"][carrier],np.add(z["pos"][b["port"]],ops["exchange"]["offset_m"])) and near(new["V"],point(z,idx[partition(pre["recipe"])[b["port"]]],b["port"])) and near(np.subtract(zz["P"],z["P"]),ex["dP"]) and near(zz["L"]-z["L"],ex["dL"]) and near(zz["K"]-z["K"],ex["dK"]),"boundary physics")
            require(not f["connected"] and m["phase"]=="settled","continuation phase")
            require(all(near(n["physical"]["pos"][k],np.asarray(x)+(step-exstep)*dt*point(zz,idx[partition(post["recipe"])[k]],k),1e-8) for k,x in zz["pos"].items()),"continuation coasting")
        # Restore the current model, not any prior checkpoint or replayed trajectory.
        s.owners=owners;s.roles=roles;s.states=states;s.edges=edges;s.links=links;s.stock=stock;s.f=copy.deepcopy(f);s.recipe=copy.deepcopy(n["recipe"]);s.recipe_t=n["recipe_t"];s.history=copy.deepcopy(growth);s.loss=n["loss"];s.step=step
        s.m,s.d=s.build(s.recipe,s.recipe_t,s.f);s.idx={q["key"]:i for i,q in enumerate(s.recipe)}
        require(exact(anchor_offset(s),p["anchor_offset"]),"anchor offset")
        raw=base64.b64decode(n["vector"],validate=True);size=mj.mj_stateSize(s.m,MASK)
        require(type(p["size"])==int and p["size"]==size and len(raw)==8*size,"vector length")
        arr=np.frombuffer(raw,dtype="<f8").astype(np.float64);require(np.isfinite(arr).all(),"vector finite")
        mj.mj_setState(s.m,s.d,arr,MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,MASK)
        j.a=copy.deepcopy(act);j.r=copy.deepcopy(m);j.exchange=copy.deepcopy(ex);j.w=copy.deepcopy(w)
        require(not np.any(s.d.xfrc_applied) and np.array_equal(s.d.qfrc_applied,j.boundary_force()),"native force")
        require(s.units()+4+debit==s.energy_initial,"energy units")
        bal=j.balance();require(abs(bal["residual"])<=3*dt+1e-8 and near(bal["P_residual"],[0.,0.],1e-8) and abs(bal["L_residual"])<=1e-8,"balance")
        require(exact(j.payload(),p),"exact native readback")
        return j
