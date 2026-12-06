"""Independent J05-R02 geometry and paired noninterference evaluator."""
import copy,hashlib,importlib.util,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"T01-J03"))
from evaluate_j03 import near,mechanical,ledger,bank,CASES,partition,elastic,growth,latch
from scalar_detail import detailed
sp=importlib.util.spec_from_file_location("sizing",ROOT/"T01-J05-R01"/"sizing.py")
sizing=importlib.util.module_from_spec(sp);sp.loader.exec_module(sizing)
NEG={"digest","fixture-hash","wrong-force","wrong-group"}
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def without_vector(x):
    if isinstance(x,dict):return {k:without_vector(v) for k,v in x.items() if k!="vector"}
    if isinstance(x,list):return [without_vector(v) for v in x]
    return x
def sense(r,obs,enabled):
    muted=copy.deepcopy(obs);muted["public"]["range_m"]=None
    q=sizing.rays(r,muted);g=sizing.groups(r);theta=g["AP"][1]["angle"];vx,vy=g["AP"][1]["V"]
    expected=[math.cos(theta)*vx+math.sin(theta)*vy,-math.sin(theta)*vx+math.cos(theta)*vy]
    public=obs["public"];raw=obs["private"]["raw"];rng=raw if enabled and 0<=raw<=1 else None
    ok=q["ok"] and q["kind"]!="ambiguous" and public["range_m"]==rng and near(public["velocity_body_m_s"],expected) and near(public["reserve_J"],.025*r["states"]["A"]["E"])
    return dict(q,ok=bool(ok),step=r["step"],range_m=public["range_m"])
def check(r,old,raw):
    b=r["baseline"];dt=r["dt"];name=r["id"];enabled=r["enabled"];cfg=next(c for c in CASES if c[0]==name)
    _,initial,pre,post=detailed(cfg,dt,raw[dt]);n=round(.60/dt)
    C2=True;C3=True;C4=True
    obs=[sense(r["initial"]["native"],r["observation0"],enabled)]+[sense(x["pre"],x["observation"],enabled) for x in b["rounds"]]
    C2 &= len(obs)==31 and all(x["ok"] for x in obs) and all(x["step"]==i*round(.02/dt) for i,x in enumerate(obs))
    if name=="grown-plus":
        C2 &= any(x["hit"]=="R" and not x["grown"] for x in obs) and all(x["hit"]!="R" for x in obs if x["grown"]) and any(x["grown"] for x in obs)
    else:C2 &= all(not x["grown"] for x in obs)
    C2 &= any(x["latched"] for x in obs) and all(x["hit"]!="T" for x in obs if x["latched"])
    C3 &= r["command"]==r["initial"]["actuator"]["command"]==1 and len(b["trace"])==len(b["records"])==len(b["state"])==n
    C3 &= mechanical(r["initial"]["native"],initial,dt) and ledger(r["initial"]["native"],initial,dt)
    for tr,p,q in zip(b["trace"],pre,post):
        C3 &= mechanical(tr["pre"],p,dt) and mechanical(tr["post"],q,dt) and ledger(tr["post"],q,dt)
    C3 &= all(elastic(x) for x in b["fracture"]) and any(x["kind"]=="fracture" for x in b["fracture"]) and any(x["kind"]=="repair" and x["reason"] is None for x in b["fracture"])
    C3 &= len(b["growth"])==1 and growth(b["growth"][0],name=="grown-plus")
    C3 &= all(latch(x) for x in b["remodel"] if x["kind"]!="gate") and any(x["kind"]=="gate" and x["reason"]=="accepted" for x in b["remodel"])
    for k in ("trace","fracture","growth","remodel","final"):
        C3 &= near(without_vector(b[k]),without_vector(old["baseline"][k]))
    C3 &= near(without_vector(r["initial"]),without_vector(old["initial"]))
    # Each public/private observation evaluated independently; old off values only for trajectory reference.
    cp=r["checkpoint"];p=cp["checkpoint"]["payload"];nr=p["native"]["record"]
    C4 &= cp["cut"]==round(.49/dt) and all(cp[k] is True for k in ("fresh","native_exact","prefix_equal","suffix_equal","state_equal","rounds_equal","final_equal"))
    C4 &= set(cp["negative"])==NEG and all(v.startswith("checkpoint rejected:") for v in cp["negative"].values())
    C4 &= p["schema"]==3 and hashlib.sha256(canon(p)).hexdigest()==cp["checkpoint"]["sha256"] and mechanical(nr,post[cp["cut"]-1],dt) and ledger(nr,post[cp["cut"]-1],dt)
    return dict(C2=bool(C2),C3=bool(C3),C4=bool(C4),observations=obs)
def main():
    file,replay,archive=sys.argv[1:4];old={}
    with open(archive,"rb") as f:
        for line in f:
            r=json.loads(line)
            if r["id"] in ("grown-plus","ungrown-plus"):old[r["id"],r["dt"]]=r
    _,raw=bank();rows={};pairs={};checks=[]
    with open(file,"rb") as f:
        for line in f:
            r=json.loads(line);key=(r["id"],r["dt"],r["enabled"]);assert key not in rows and key[:2] in old
            result=check(r,old[key[:2]],raw);checks.append(dict(id=r["id"],dt=r["dt"],enabled=r["enabled"],**result))
            # Exact hashes cover native vectors and all non-observation transaction fields.
            rows[key]=(r["baseline"]["state"],r["initial"],r["baseline"]["final"],r["command"])
    want={(name,dt,e) for name in ("grown-plus","ungrown-plus") for dt in (.001,.0005) for e in (False,True)}
    obs=[(q["dt"],x) for q in checks if q["enabled"] for x in q["observations"]]
    before=[x for dt,x in obs if x["step"]*dt<.145];after=[x for dt,x in obs if x["step"]*dt>=.145];post=[x for dt,x in obs if x["step"]*dt>.54]
    def counts(q):return {k:sum(x["kind"]==k for x in q) for k in ("in-range","overrange","absent","ambiguous")}
    coverage=any(x["kind"]=="in-range" for x in before) and any(x["kind"]=="in-range" for x in after) and any(x["kind"] in ("overrange","absent") for x in after) and any(x["kind"] in ("overrange","absent") for x in post)
    C={"C1":True,"C2":coverage and all(q["C2"] for q in checks),"C3":set(rows)==want and all(q["C3"] for q in checks) and all(rows[k[:2]+(False,)]==rows[k[:2]+(True,)] for k in want if k[2]),"C4":all(q["C4"] for q in checks),"C5":set(rows)==want and Path(file).read_bytes()==Path(replay).read_bytes()}
    print("VERDICT="+json.dumps(dict(criteria=C,coverage=dict(before=counts(before),after=counts(after),after_latch=counts(post)),rows=[{k:v for k,v in q.items() if k!="observations"} for q in checks],pass_all=all(C.values())),sort_keys=True,separators=(",",":")))
    if not all(C.values()):sys.exit(1)
if __name__=="__main__":main()
