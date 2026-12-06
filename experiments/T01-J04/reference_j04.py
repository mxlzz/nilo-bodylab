"""J04 exact discrete reference, no native runtime import. Frozen D09 delta law."""
import copy,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location("d09_eval",ROOT/"D09-A01"/"evaluate.py")
d09=importlib.util.module_from_spec(sp);sp.loader.exec_module(d09)
CASES=("local-wear","local-no-wear","remote-wear")
def load_cuts(path):
    out={}
    with open(path,"rb") as f:
        for line in f:
            r=json.loads(line)
            if r["id"]=="grown-plus":
                dt=r["dt"];q=next(x for x in r["checkpoints"] if x["cut"]==round(.56/dt))
                assert q["fresh"] and q["native_exact"] and q["all_equal"]
                out[dt]=q["checkpoint"]
    assert set(out)=={.001,.0005}
    return out
def state(o,d,owner):
    p,c=(o["nodes"][owner+k] for k in ("P","C"))
    return (p["fuel"],c["fuel"],o["E"],p["integrity"],c["integrity"],p["precursor"],c["precursor"],p["waste"],c["waste"],d["x"],d["z"],d["d"],o["Q"])
def install(o,d,owner,t):
    a,b,e,p,c,mp,mc,wp,wc,x,z,drive,q=t
    o["nodes"][owner+"P"]=dict(fuel=a,integrity=p,precursor=mp,waste=wp)
    o["nodes"][owner+"C"]=dict(fuel=b,integrity=c,precursor=mc,waste=wc)
    o["E"]=e;o["Q"]=q;d.update(x=x,z=z,d=drive)
def units(s,d):
    return 4*(sum(n["fuel"] for o in s.values() for n in o["nodes"].values())+d["x"])+d["d"]+sum(o["E"]+o["Q"] for o in s.values())
def inventory(s,d):
    return (d["x"]+d["z"],{a:{k:n["integrity"]+n["precursor"]+n["waste"] for k,n in o["nodes"].items()} for a,o in s.items()})
def predict(initial,kind,n=12):
    assert kind in CASES and 0<=n<=12
    s=copy.deepcopy(initial["states"]);d=copy.deepcopy(initial["stock"])
    e0=units(s,d);inv=inventory(s,d);rows=[];first=None
    for i in range(1,n+1):
        events=[]
        for owner in ("A","B"):
            touch=owner=="A" and kind!="remote-wear"
            wear=owner=="A" and kind!="local-no-wear"
            o=s[owner];t=state(o,d,owner);orig=t;accepted={}
            for op in d09.OPS:
                q=d09.transitions(t,touch,True,wear).get(op);accepted[op]=q is not None
                if q is not None:t=q
                assert d09.valid(t,orig) and d09.units(t)==d09.units(orig)
            install(o,d,owner,t)
            assert units(s,d)==e0 and inventory(s,d)==inv
            events.append(dict(owner=owner,touch=touch,accepted=accepted))
        t=state(s["A"],d,"A")
        if first is None and d09.trap(t,True):first=i
        rows.append(dict(round=i,states=copy.deepcopy(s),stock=copy.deepcopy(d),events=events,terminal=d09.trap(t,True)))
    return dict(rows=rows,terminal_round=first,states=s,stock=d)
def certificate(p,kind):
    t=state(p["states"]["A"],p["stock"],"A");wear=kind!="local-no-wear"
    # Optimistic finite subset; analytic closure for terminal is independent of stock.
    q=d09.reach(t,True,wear)
    assert q["bad"]==q["violations"]==0
    if kind=="local-wear":
        assert t[2]==t[4]==0 and not q["basal"] and not q["renewal"]
    else:
        assert q["basal"] and q["renewal"]
    return q
def preflight(cuts):
    out=[]
    for dt,obj in sorted(cuts.items()):
        initial=obj["payload"]["native"]["record"]
        assert initial["states"]["A"]["E"]==0 and initial["stock"]==dict(x=72,d=72,z=28)
        for kind in CASES:
            p=predict(initial,kind);a=p["states"]["A"];b=p["states"]["B"]
            assert b["E"]==initial["states"]["B"]["E"]-12
            assert b["Q"]==initial["states"]["B"]["Q"]+12
            e=[r["events"][0]["accepted"] for r in p["rows"]]
            counts={op:sum(x[op] for x in e) for op in d09.OPS}
            if kind=="local-wear":
                assert p["terminal_round"]==8 and counts==dict(intake=4,transfer=4,convert=4,basal=8,**{"repair-p":2,"repair-c":2})
                assert a["E"]==0 and p["stock"]==dict(x=68,d=68,z=32)
                assert all(a["nodes"][k]==dict(fuel=0,integrity=0,precursor=0,waste=4) for k in ("AP","AC"))
            elif kind=="local-no-wear":
                assert p["terminal_round"] is None and a["E"]==24 and p["stock"]==dict(x=60,d=60,z=40) and counts["basal"]==counts["convert"]==12
            else:
                assert p["terminal_round"] is None and a["E"]==0 and p["stock"]==initial["stock"] and not any(counts.values())
            out.append(dict(dt=dt,kind=kind,initial_sha=obj["sha256"],counts=counts,terminal_round=p["terminal_round"],final=p["states"],stock=p["stock"],reach=certificate(p,kind)))
    return out
if __name__=="__main__":print(json.dumps(preflight(load_cuts(sys.argv[1])),sort_keys=True,separators=(",",":")))
