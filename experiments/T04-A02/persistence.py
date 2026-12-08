"""T04 live-body early-cut checkpoint. No mechanical prefix replay."""
import base64,copy,itertools,math,platform,sys
from pathlib import Path
import importlib.metadata as md
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"T04-A01"))
from body_contract import canon,decode,digest,fields,require,Templates,preflight
from separated_joint import SeparatedJoint,admission
from driver import MASK,new_history
from checkpoint import sources,anchor_offset
from scene import mj,v,point,partition
from transactions import Scene,INERT
import numpy as np
NS="bodylab.t04.live";SCHEMA=1
NEUTRAL=dict(reason=None,command=0,debit=0,phase="settled",escrow=0.,heat=0.,work=0.)
PAID=dict(reason=None,command=1.0,debit=4,phase="active",escrow=.1,heat=0.,work=0.)
def eq(a,b,why):require(canon(a)==canon(b),why)
def near(a,b,tol=1e-10):
    a=np.asarray(a);b=np.asarray(b)
    require(a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all() and np.allclose(a,b,rtol=0,atol=tol),"numeric invariant")
def h(x):return digest(canon(x))
def envelope(p):
    q=dict(namespace=NS,schema=SCHEMA,payload=p)
    return dict(q,sha256=h(q))
def metadata(contract,request,horizon,cut):
    fields(contract,"templates instances scene")
    result=preflight(Templates(contract["templates"]),contract["instances"],contract["scene"])
    inp,dt,ops=result["input"],result["dt"],result["operations"]
    require(type(cut)==int and cut in (round(.02/dt),round(.04/dt)),"supported cut")
    require(type(horizon)==float and horizon== (ops["end_s"] if request is not None and request.get("command")==1 else .06),"horizon")
    owner=inp["bindings"]["core_owner"]
    if request is not None:
        fields(request,"owner command");require(type(request["owner"])==str and request["owner"]==owner and type(request["command"])==int and request["command"] in (0,1),"admission request")
    source=sources()
    for k in ("T02-B01/constructor.py","T01-C01/run.py","T01-C01/config.json","T04-A01/body_contract.py","T04-A01/separated_joint.py","T04-A01/live_step.py","T04-A01/c3_worker.py","T04-A02/persistence.py","T04-A02/worker.py"):
        source[k]=digest((ROOT/k).read_bytes())
    return dict(contract=copy.deepcopy(contract),contract_sha=h(contract),templates={k:h(t) for k,t in contract["templates"].items()},
                instances_sha=h(contract["instances"]),scene_sha=h(contract["scene"]),operations_sha=h(ops),input_sha=h(inp),
                dt=dt,horizon=horizon,cut=cut,sources=source,core=md.version("mujoco-core"),numpy=np.__version__,
                python=platform.python_version(),machine=platform.machine(),mask=int(MASK),
                admission=dict(request=copy.deepcopy(request),receipt=None if request is None else bool(request["command"]),cursor=0 if request is not None else None))
def snapshot(j):
    public,ray=j.s.observe(j.input["fixture"]["sensor"])
    return dict(record=j.record(),public=public,ray=ray,initial_observation=j.obs0,initial_ray=j.ray0,
                initial_energy=j.initial_energy,initial_momentum=j.initial_momentum,balance=j.balance(),
                size=mj.mj_stateSize(j.s.m,MASK),anchor_offset=anchor_offset(j.s))
def capture(j,contract,request,horizon,witness):
    meta=metadata(contract,request,horizon,j.s.step)
    return envelope(dict(meta=meta,state=snapshot(j),witness=copy.deepcopy(witness)))
def energy(r):
    n=r["native"];z=n["physical"];a=r["actuator"];m=r["remodel"]
    units=4*(sum(v["fuel"] for s in n["states"].values() for v in s["nodes"].values())+n["stock"]["x"])+n["stock"]["d"]+sum(s["E"]+s["Q"] for s in n["states"].values())
    K=sum(.5*b["M"]*sum(v*v for v in b["V"])+.5*b["I"]*b["w"]**2 for b in z["bodies"]);near(K,z["K"])
    D=math.dist(*n["connector"]["sites"]);near(D,n["connector"]["D"])
    U=2*(D-n["fracture"]["rest"])**2 if n["fracture"]["connected"] else 0.;near(U,n["connector"]["U"])
    return .025*units+K+U+n["fracture"]["sink"]+n["loss"]+a["escrow"]+a["heat"]+m["escrow"]+m["heat"]+m["fixture_loss"]+m["release_loss"]
def inventory(n,ids,mass):
    z=n["physical"];require(set(z["pos"])==set(n["topology"]["owners"])==set(partition(n["recipe"]))==ids,"material identity")
    near(sum(x["M"] for x in z["bodies"]),mass,1e-12)
    require(all(math.dist(a,b)>=.5-1e-8 for a,b in itertools.combinations(z["pos"].values(),2)),"overlap")
    for a,s in n["states"].items():
        require(set(s["nodes"])==set(n["topology"]["roles"][a])=={k for k,v in n["topology"]["owners"].items() if v==a},"owner isolation")
        require(all(type(x)==int and x>=0 for x in [s["E"],s["Q"]]+[x for v in s["nodes"].values() for x in v.values()]),"integer stocks")
    require(all(type(x)==int and x>=0 for x in n["stock"].values()),"donor stock")
    f=n["fracture"];require(all(type(f[k])==int and f[k]>=0 for k in ("precursor","link","waste","bulk_units")) and sum(f[k] for k in ("precursor","link","waste","bulk_units"))==50 and f["link"]==int(f["connected"]),"connector inventory")
def validate_witness(j,meta,w,state):
    s=j.s;b=s.b;dt=j.dt;cut=meta["cut"];period=round(.02/dt);owner=b["core_owner"];member=b["connector_member"]
    n0=s.record();last=j.record();act=copy.deepcopy(NEUTRAL)
    if meta["admission"]["receipt"]:
        require(admission(meta["admission"]["request"],owner,0,True,True,n0["states"][owner]["E"],act),"paid admission")
        last["native"]["states"][owner]["E"]-=4;act=copy.deepcopy(PAID)
    last["actuator"]=copy.deepcopy(act);ids=set(n0["physical"]["pos"]);E0=j.initial_energy;P0=j.initial_momentum["P"];L0=j.initial_momentum["L"]
    require(type(w)==list and len(w)==cut,"witness count")
    for i,t in enumerate(w,1):
        fields(t,"actuation pre after_react observation physiology fracture growth remodel prefix_post boundary record balance")
        p=t["pre"];prev=last["native"];n=t["record"]["native"]
        require(type(p["step"])==int and p["step"]==i and n["step"]==i,"witness cursor");near(p["physical"]["t"],i*dt);near(n["physical"]["t"],i*dt)
        for k in ("recipe","recipe_t","topology","states","stock","fracture","history","loss"):eq(p[k],prev[k],"pre continuity "+k)
        inventory(p,ids,s.mass);inventory(n,ids,s.mass)
        require(not t["growth"] and not t["remodel"] and t["boundary"] is None and t["record"]["exchange"] is None,"early cut only")
        eq(t["record"]["remodel"],new_history(),"prehistory")
        pulse=t["actuation"]["pulse"];require(pulse is not None,"pulse phase")
        if act["phase"]=="active" and (not prev["fracture"]["connected"] or prev["topology"]["owners"][member]!=owner):
            act["heat"]+=act["escrow"];act["escrow"]=0.;act["phase"]="settled"
        active=act["phase"]=="active";force=[0.]*(3*len(p["recipe"]));idx={g["key"]:k for k,g in enumerate(p["recipe"])}
        if active:
            k=3*idx[b["core_group"]];l=3*idx[b["connector_group"]]
            force[k:k+2]=b["axis"];force[l:l+2]=[-v for v in b["axis"]]
        near(pulse["applied"],force);work=p["connector"]["D"]-prev["connector"]["D"] if active else 0.
        near(pulse["work"],work);require(work>=0 and act["escrow"]-2*work>=0,"work budget")
        # Preserve exact native arithmetic using verified recorded work.
        work=pulse["work"];act["work"]+=work;act["escrow"]-=2*work;act["heat"]+=work
        eq(pulse["actuator"],act,"motion ledger");eq(t["record"]["actuator"],act,"actuator state")
        require(all(t["actuation"][k]==0 for k in ("history_force","paid_force","history_work","internal_work")),"no history force")
        chemical=copy.deepcopy(p)
        if i%period==0:
            events=t["physiology"];require(type(events)==list and [e["owner"] for e in events]==s.priority,"round priority")
            z=p["physical"];part=partition(p["recipe"]);di=idx[part[b["donor"]]]
            for e in events:
                a=e["owner"];rr=chemical["topology"]["roles"][a];ll=chemical["topology"]["links"][a];geo=e["geometry"];touch={}
                require(set(geo["ports"])=={k for k,r in rr.items() if r=="port"} and [x["edge"] for x in geo["links"]]==ll,"reaction geometry")
                for k,g in geo["ports"].items():
                    gap=math.dist(z["pos"][k],z["pos"][b["donor"]])-.5
                    speed=float(np.linalg.norm(point(z,idx[part[k]],k)-point(z,di,b["donor"])))
                    near(g["geometric"],gap);near(g["native"],min(2.,gap),1e-8);near(geo["relative_speed"][k],speed)
                    touch[k]=abs(gap)<=1e-8 and abs(g["native"])<=1e-8 and speed<=1e-8
                for link in geo["links"]:
                    x,y=link["edge"];near(link["geometric"],math.dist(z["pos"][x],z["pos"][y])-.5);near(link["native"],0.,1e-8)
                obs=dict(touch=touch,reserve_J=.025*chemical["states"][a]["E"]);eq(e["obs"],obs,"reaction observation")
                local=copy.deepcopy(chemical["states"][a])|chemical["stock"]
                ev=v.react(local,rr,ll,obs,geo,False,True)
                for k in ("intake","accepted","converts","basal","repairs"):eq(e[k],ev[k],"reaction "+k)
                chemical["states"][a]={k:local[k] for k in ("nodes","E","Q")};chemical["stock"]={k:local[k] for k in ("x","z","d")}
                if a==owner and not ev["basal"]:chemical["fracture"]["deficits"]+=1
            eq(t["after_react"],chemical,"reaction ledger")
        else:require(t["physiology"] is None and t["after_react"] is None and t["observation"] is None,"round timing")
        f=chemical["fracture"];co=chemical["connector"];top=chemical["topology"];st=chemical["states"]
        want=None;reason=None
        if f["connected"] and co["U"]>=j.input["fixture"]["body"]["fracture"]["threshold"]:want="fracture"
        elif not f["connected"] and f["broken"] is not None and i-f["broken"]>=period:
            reason="reach" if co["D"]>.96 else "precursor" if f["precursor"]<1 else "reserve" if st[owner]["E"]<2 else None
            want="repair"
        tx=t["fracture"];before=copy.deepcopy(chemical)
        if want and reason is not None:
            count=f["rejections"].get(reason,0);f["rejections"][reason]=count+1
            require(len(tx)==int(count==0),"repair rejection coverage")
            if tx:
                require(tx[0]["reason"]==reason and tx[0]["kind"]=="repair","repair reason");eq(tx[0]["pre"],before,"reject pre");eq(tx[0]["post"],chemical,"reject post")
        elif want:
            require(len(tx)==1 and tx[0]["kind"]==want and tx[0].get("reason") is None,"connector transition")
            e=tx[0];eq(e["pre"],before,"transition pre")
            if want=="fracture":
                f.update(connected=False,broken=i,link=0,waste=f["waste"]+1,sink=f["sink"]+co["U"],rejections={})
                f["history"].append(dict(kind=want,step=i,rest=f["rest"],energy=co["U"]))
                eq(st[owner]["nodes"].pop(member),INERT,"inert detach");top["roles"][owner].pop(member);top["owners"][member]="environment"
            else:
                f.update(connected=True,rest=co["D"],precursor=f["precursor"]-1,link=1)
                f["history"].append(dict(kind=want,step=i,rest=f["rest"],energy=.05))
                st[owner]["E"]-=2;st[owner]["Q"]+=2;st[owner]["nodes"][member]=copy.deepcopy(INERT);top["roles"][owner][member]="inert";top["owners"][member]=owner
            z=before["physical"];recipe=[dict(key=g["key"],members=[[k,z["pos"][k]] for k,_ in g["members"]],velocity=[*z["bodies"][ix]["V"],z["bodies"][ix]["w"]]) for ix,g in enumerate(before["recipe"])]
            chemical["recipe"]=recipe;chemical["recipe_t"]=z["t"]
            after=e["post"];near(after["physical"]["P"],z["P"]);near(after["physical"]["L"],z["L"]);near(after["physical"]["K"],z["K"])
            for k in ids:near(after["physical"]["pos"][k],z["pos"][k])
            near(after["connector"]["U"],0.);near(after["connector"]["sites"],co["sites"])
            for k in chemical:
                if k not in ("physical","vector","connector"):eq(after[k],chemical[k],"transition "+k)
            chemical=copy.deepcopy(after)
        else:require(not tx,"unexpected connector event")
        for k in chemical:
            if k not in ("physical","vector","connector"):eq(n[k],chemical[k],"post-step "+k)
        eq(t["prefix_post"],t["record"],"no boundary")
        residual=energy(t["record"])-E0;near(t["balance"]["residual"],residual);near(t["balance"]["energy"],energy(t["record"]));near(t["balance"]["external"],0.)
        require(abs(residual)<=3*dt,"energy residual");near(n["physical"]["P"],P0);near(n["physical"]["L"],L0)
        near(t["balance"]["P_residual"],np.asarray(n["physical"]["P"])-P0);near(t["balance"]["L_residual"],n["physical"]["L"]-L0)
        last=t["record"]
    eq(state["record"],last,"witness final");eq(state["initial_observation"],j.obs0,"initial observation");eq(state["initial_ray"],j.ray0,"initial ray")
    eq(state["initial_energy"],E0,"initial energy");eq(state["initial_momentum"],j.initial_momentum,"initial momentum")
    eq(state["balance"],w[-1]["balance"],"final balance witness")
def restore(contract,request,horizon,cut,obj):
    try:
        fields(obj,"namespace schema payload sha256")
        require(obj["namespace"]==NS and type(obj["schema"])==int and obj["schema"]==SCHEMA,"checkpoint namespace/schema")
        p=obj["payload"];require(obj["sha256"]==envelope(p)["sha256"],"checkpoint digest")
        fields(p,"meta state witness");meta=metadata(contract,request,horizon,cut);eq(p["meta"],meta,"checkpoint binding")
        st=p["state"];fields(st,"record public ray initial_observation initial_ray initial_energy initial_momentum balance size anchor_offset")
        n=st["record"]["native"];require(type(n["step"])==int and n["step"]==cut and len(p["witness"])==cut,"checkpoint cursor/witness")
        raw=base64.b64decode(n["vector"],validate=True);require(type(st["size"])==int and st["size"]>0 and len(raw)==8*st["size"],"vector size")
        arr=np.frombuffer(raw,dtype="<f8").astype(np.float64);require(np.isfinite(arr).all(),"vector finite")
        j=SeparatedJoint(contract);s=j.s
        validate_witness(j,meta,p["witness"],st)
        top=n["topology"];s.owners=copy.deepcopy(top["owners"]);s.roles=copy.deepcopy(top["roles"]);s.edges=copy.deepcopy(top["edges"]);s.links=copy.deepcopy(top["links"])
        s.states=copy.deepcopy(n["states"]);s.stock=copy.deepcopy(n["stock"]);s.f=copy.deepcopy(n["fracture"]);s.recipe=copy.deepcopy(n["recipe"]);s.recipe_t=n["recipe_t"];s.history=copy.deepcopy(n["history"]);s.loss=n["loss"];s.step=cut
        s.m,s.d=s.build(s.recipe,s.recipe_t,s.f);s.idx={g["key"]:i for i,g in enumerate(s.recipe)}
        require(mj.mj_stateSize(s.m,MASK)==st["size"],"native vector size");eq(anchor_offset(s),st["anchor_offset"],"material anchor")
        mj.mj_setState(s.m,s.d,arr,MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,MASK)
        j.a=copy.deepcopy(st["record"]["actuator"]);j.r=copy.deepcopy(st["record"]["remodel"]);j.exchange=None
        require(s.force_free(),"restored boundary force")
        eq(snapshot(j),st,"exact reconstructed state")
        eq(capture(j,contract,request,horizon,p["witness"]),obj,"exact envelope readback")
        return j
    except (KeyError,TypeError,IndexError,AttributeError,OverflowError,AssertionError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
