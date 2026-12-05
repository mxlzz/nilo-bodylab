"""Reference-only sizing/fixture checks; no native imports, no simulation evidence."""
import json,sys
from pathlib import Path
from evaluate import reference,IDS,near
HERE=Path(__file__).resolve().parent
cfg={c["id"]:c for c in json.loads((HERE/"config.json").read_text())}
assert set(cfg)==set(IDS)
base=json.loads((HERE.parent/"T01-E01/config.json").read_text())
base=next(x for x in base if x["id"]=="nominal-local")
import copy
cases=[("nominal-zero",40,0,True,True,2,"local"),("nominal-pulse",40,1,True,True,2,"local"),("scarce-zero",22,0,True,True,2,"local"),("scarce-pulse",22,1,True,True,2,"local"),("dry-pulse",40,1,True,True,0,"local"),("low-reserve",3,1,True,True,2,"local"),("repair-off",40,1,True,True,2,"off"),("disabled",40,1,False,False,2,"local")]
for k,E,cmd,motor,sensor,p,mode in cases:
    body=copy.deepcopy(base);next(o for o in body["organisms"] if o["id"]=="A")["E"]=E;body["fracture"].update(precursor=p,mode=mode)
    assert cfg[k]==dict(id=k,body=body,command=cmd,motor=motor,sensor=sensor)
out=[]
for dt in (.001,.0005):
    by={}
    for k in IDS:
        ini,a,rows,events,rounds,history=reference(cfg[k],dt)
        f=rows[-1]["post"];act=rows[-1]["actuator"];e0=ini["A"][0]+a["debit"]
        maxE=max(abs(.025*(sum(q["A"])+sum(q["B"])+4*q["stock"]["x"]+q["stock"]["d"]-500-e0)+r["actuator"]["escrow"]+r["actuator"]["heat"]+q["K"]+q["U"]+q["sink"]-ini["K"]) for r in rows for q in (r["pre"],r["post"]))
        assert len(rows)==round(.4/dt) and len(rounds)==20 and maxE<=dt
        assert all(r["work"]>=0 and r["actuator"]["escrow"]>=0 for r in rows)
        assert act["phase"]=="settled" and act["escrow"]==0 and near(act["heat"]+act["work"],.025*a["debit"])
        assert all(sum(r["post"]["material"])==50 and min(r["post"]["A"])>=0 for r in rows)
        by[k]=dict(id=k,dt=dt,events=events,connected=f["connected"],deficits=f["deficits"],reserve=f["A"][0],work=act["work"],maxE=maxE)
        out.append(by[k])
    assert [i for i,t,r in by["nominal-zero"]["events"] if t=="fracture"]==([183] if dt==.001 else [366])
    assert [i for i,t,r in by["nominal-pulse"]["events"] if t=="fracture"]==([153,332] if dt==.001 else [307,664])
    assert by["scarce-zero"]["deficits"]==0 and by["scarce-pulse"]["deficits"]==4 and by["low-reserve"]["deficits"]==17
    assert by["scarce-zero"]["connected"] and not by["scarce-pulse"]["connected"]
assert all(next(r for r in out if r["id"]==k and r["dt"]==.0005)["maxE"]<=.75*next(r for r in out if r["id"]==k and r["dt"]==.001)["maxE"] for k in IDS)
print("REFERENCE_PREFLIGHT="+json.dumps(dict(pass_all=True,rows=out),sort_keys=True))
