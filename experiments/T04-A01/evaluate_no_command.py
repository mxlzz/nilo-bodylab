"""Offline C3 no-command physical evaluator, no native or runtime imports."""
import copy,itertools,math
from evaluate_c1 import ck,canon
NEUTRAL=dict(reason=None,command=0,debit=0,phase="settled",escrow=0.,heat=0.,work=0.)
def eq(a,b,why):ck(canon(a)==canon(b),why)
def near(a,b,tol=1e-10):ck(math.isfinite(a) and math.isfinite(b) and abs(a-b)<=tol,"numeric mismatch: "+str((a,b,tol)))
def units(n):
    return 4*(sum(v["fuel"] for a in n["states"].values() for v in a["nodes"].values())+n["stock"]["x"])+n["stock"]["d"]+sum(a["E"]+a["Q"] for a in n["states"].values())
def energy(r):
    n=r["native"];a=r["actuator"];m=r["remodel"];z=n["physical"];c=n["connector"]
    kinetic=sum(.5*b["M"]*sum(v*v for v in b["V"])+.5*b["I"]*b["w"]**2 for b in z["bodies"])
    near(kinetic,z["K"])
    D=math.dist(*c["sites"]);near(D,c["D"])
    elastic=2*(D-n["fracture"]["rest"])**2 if n["fracture"]["connected"] else 0.
    near(elastic,c["U"])
    return .025*units(n)+kinetic+elastic+n["fracture"]["sink"]+n["loss"]+a["escrow"]+a["heat"]+m["escrow"]+m["heat"]+m["fixture_loss"]+m["release_loss"]
def inventory(n,ids):
    ck(set(n["physical"]["pos"])==ids and set(n["topology"]["owners"])==ids,"material identities")
    flat=[k for g in n["recipe"] for k,_ in g["members"]]
    ck(len(flat)==len(ids) and set(flat)==ids,"material partition")
    near(sum(b["M"] for b in n["physical"]["bodies"]),len(ids),1e-12)
    for a,st in n["states"].items():
        ck(set(st["nodes"])==set(n["topology"]["roles"][a]),"owner roles")
        ck(all(n["topology"]["owners"][k]==a for k in st["nodes"]),"owner isolation")
        vals=[st["E"],st["Q"]]+[v for node in st["nodes"].values() for v in node.values()]
        ck(all(type(v)==int and v>=0 for v in vals),"nonnegative integer state")
    ck(all(type(v)==int and v>=0 for v in n["stock"].values()),"nonnegative external stock")
    ck(n["stock"]["x"]+n["stock"]["z"]==100 and n["stock"]["d"]==n["stock"]["x"],"finite donor")
    f=n["fracture"];ck(sum(f[k] for k in ("precursor","link","waste","bulk_units"))==50,"connector inventory")
    ck(all(math.dist(a,b)>=.5-1e-8 for a,b in itertools.combinations(n["physical"]["pos"].values(),2)),"nonoverlap")
def reaction(t,bindings,priority):
    p=t["pre"];q=t["after_react"];events=t["physiology"]
    eq(p["physical"],q["physical"],"reaction mechanics");eq(p["vector"],q["vector"],"reaction vector")
    want=copy.deepcopy(p["states"]);stock=copy.deepcopy(p["stock"])
    pos=p["physical"]["pos"];part={n:i for i,g in enumerate(p["recipe"]) for n,_ in g["members"]}
    donor=bindings["donor"];ck([e["owner"] for e in events]==priority,"reaction owner order")
    basal={}
    for e in events:
        a=e["owner"];st=want[a];nodes=st["nodes"];roles=p["topology"]["roles"][a]
        port=next(n for n in roles if roles[n]=="port");conv=next(n for n in roles if roles[n]=="converter")
        gp=e["geometry"]["ports"][port];gap=math.dist(pos[port],pos[donor])-.5
        near(gp["geometric"],gap);near(gp["native"],min(2.,gap))
        v1=p["physical"]["bodies"][part[port]]["V"];v2=p["physical"]["bodies"][part[donor]]["V"]
        speed=math.dist(v1,v2);near(e["geometry"]["relative_speed"][port],speed)
        touch=abs(gap)<=1e-8 and abs(gp["native"])<=1e-8 and speed<=1e-8
        eq(e["obs"]["touch"],{port:touch},"local contact")
        near(e["obs"]["reserve_J"],.025*st["E"],1e-12)
        ck(p["topology"]["links"][a]==[[port,conv]],"local transport")
        links=e["geometry"]["links"];ck(len(links)==1 and links[0]["edge"]==[port,conv],"link identity")
        near(links[0]["geometric"],math.dist(pos[port],pos[conv])-.5);near(links[0]["native"],0.)
        u,v=nodes[port],nodes[conv]
        intake=bool(touch and u["integrity"]>0 and u["fuel"]==0 and stock["x"]>0 and stock["d"]>0)
        eq(e["intake"],[[port,intake]],"intake")
        if intake:
            u["fuel"]+=1;stock["x"]-=1;stock["z"]+=1;stock["d"]-=1;st["Q"]+=1
        transfer=u["fuel"]==1 and v["fuel"]==0 and abs(links[0]["native"])<=1e-8 and abs(links[0]["geometric"])<=1e-8
        eq(e["accepted"],[[port,conv]] if transfer else [],"transfer")
        if transfer:u["fuel"]-=1;v["fuel"]+=1
        convert=v["fuel"]==1 and v["integrity"]>0
        eq(e["converts"],[[conv,convert]],"conversion")
        if convert:v["fuel"]-=1;st["E"]+=3;st["Q"]+=1
        paid=st["E"]>0;eq(e["basal"],paid,"basal")
        if paid:st["E"]-=1;st["Q"]+=1
        basal[a]=paid
        repairs=[]
        for k in (port,conv):
            node=nodes[k]
            if node["integrity"]>=2:continue
            ok=node["precursor"]>0 and st["E"]>0;repairs.append([k,ok])
            if ok:node["precursor"]-=1;node["integrity"]+=1;st["E"]-=1;st["Q"]+=1
        eq(sorted(e["repairs"]),sorted(repairs),"local repair")
    eq(q["states"],want,"independent owner ledger");eq(q["stock"],stock,"independent donor ledger")
    ck(units(p)==units(q),"reaction energy units")
    return basal
def verify_no_command(r,root):
    import json
    def load(k):return json.loads((root/k).read_bytes())
    b=r["input"]["bindings"];dt=r["dt"];end=round(.06/dt);period=round(.02/dt)
    init=load("initial.json")["record"];meta=load("boundary.json");n0=init["native"]
    ids=set(n0["physical"]["pos"]);E0=energy(init);P0=n0["physical"]["P"];L0=n0["physical"]["L"]
    near(meta["initial_energy"],E0);eq(meta["initial_momentum"],dict(P=P0,L=L0),"initial momentum")
    eq(init["actuator"],NEUTRAL,"initial neutral");inventory(n0,ids)
    rounds=[];maxerr=0.;last=init;i=0
    with (root/"trace.jsonl").open("rb") as f:
        for i,line in enumerate(f,1):
            t=json.loads(line);rec=t["record"];n=rec["native"];p=t["pre"];act=t["actuation"];pulse=act["pulse"]
            ck(n["step"]==p["step"]==i,"cursor");near(n["physical"]["t"],i*dt)
            for v in (n,p):inventory(v,ids)
            eq(rec["actuator"],NEUTRAL,"neutral throughout");eq(pulse["actuator"],NEUTRAL,"pulse neutral")
            ck(not any(pulse["applied"]) and pulse["work"]==0 and all(act[k]==0 for k in ("history_force","paid_force","history_work","internal_work")),"zero applied motor")
            ck(not t["growth"] and not t["remodel"] and t["boundary"] is None and rec["exchange"] is None,"prefix exclusions")
            eq(p["states"],last["native"]["states"],"no implicit chemical motion");eq(p["stock"],last["native"]["stock"],"stock continuity")
            if i%period==0:
                result=reaction(t,b,r["input"]["priority"]);ck(result[b["core_owner"]],"active basal progression")
                rounds.append(dict(step=i,basal=result))
            else:ck(t["physiology"] is None and t["after_react"] is None and t["observation"] is None,"round timing")
            chemical=t["after_react"] if i%period==0 else p
            want=copy.deepcopy(chemical["states"]);top=copy.deepcopy(chemical["topology"])
            for tx in t["fracture"]:
                if tx.get("reason") is not None:
                    eq(tx["pre"]["states"],tx["post"]["states"],"rejected repair state")
                    eq(tx["pre"]["topology"],tx["post"]["topology"],"rejected repair topology")
                    continue
                a=b["core_owner"];member=b["connector_member"];f0=tx["pre"]["fracture"];f1=tx["post"]["fracture"]
                if tx["kind"]=="fracture":
                    ck(f0["connected"] and not f1["connected"] and tx["pre"]["connector"]["U"]>=.01,"fracture predicate")
                    near(f1["sink"]-f0["sink"],tx["pre"]["connector"]["U"])
                    ck(want[a]["nodes"][member]==dict(fuel=0,integrity=0,precursor=0,waste=0),"detached material state")
                    del want[a]["nodes"][member];del top["roles"][a][member];top["owners"][member]="environment"
                else:
                    ck(tx["kind"]=="repair" and not f0["connected"] and f1["connected"] and i-f0["broken"]>=period and f0["precursor"]>=1 and want[a]["E"]>=2 and tx["pre"]["connector"]["D"]<=.96,"repair predicate")
                    want[a]["E"]-=2;want[a]["Q"]+=2;want[a]["nodes"][member]=dict(fuel=0,integrity=0,precursor=0,waste=0)
                    top["owners"][member]=a;top["roles"][a][member]="inert"
                eq(tx["post"]["states"],want,"connector state delta")
                eq(tx["post"]["topology"],top,"connector ownership delta")
            eq(n["states"],want,"post-step owner accounting");eq(n["stock"],chemical["stock"],"post-step donor accounting");eq(n["topology"],top,"post-step topology")
            near(t["balance"]["energy"],energy(rec))
            near(math.dist(t["balance"]["P_residual"],[x-y for x,y in zip(n["physical"]["P"],P0)]),0.)
            near(t["balance"]["L_residual"],n["physical"]["L"]-L0)
            resid=energy(rec)-E0;near(t["balance"]["residual"],resid);near(t["balance"]["external"],0.)
            ck(abs(resid)<=3*dt,"energy tolerance");maxerr=max(maxerr,abs(resid))
            near(math.dist(n["physical"]["P"],P0),0.);near(n["physical"]["L"],L0)
            last=rec
    ck(i==end and [v["step"] for v in rounds]==[period,2*period,3*period],"full basal prefix")
    eq(last,load("final.json"),"final record")
    return dict(steps=i,rounds=rounds,max_residual=maxerr,pass_all=True)
