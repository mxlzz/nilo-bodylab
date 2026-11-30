"""Frozen exact reference evaluator; does not import transitions."""
import json,sys
from fractions import Fraction as F
from pathlib import Path
root=Path(__file__).resolve().parent
cfg=json.loads((root/"config.json").read_text())
raw=json.loads(Path(sys.argv[1]).read_text())
rows={r["id"]:r for r in raw["rows"]}
def num(x): return F(x)
def account(s):
    v=lambda k:num(s[k])
    return [v("P")+20*(sum(s["motor"])+sum(s["ports"]))+v("A")+v("fragments"),v("E")/10+v("S"),v("X")+v("Z"),v("E")+10*v("X")+v("drive")+v("Q")+v("Dflow")+v("Fmotor")+v("Fport")+sum(map(num,s["defect"]))]
def invariant(s): return not any(s["ports"]) and (num(s["P"])<20 or num(s["E"])<650)
def metrics(r):
    z=r["final"]; t=r["trace"]; cp=r["checkpoint"]
    doses=[num(x["result"]["dose"]) for x in t if x["result"]["op"]=="flow"]
    p0=[x for x in t if x["tick"]==0 and x["result"]["op"]=="p"]
    m0=[x for x in t if x["tick"]==0 and x["result"]["op"]=="m"]
    p1=[x for x in t if x["result"]["op"]=="p1"][0]
    first=next((x["tick"] for x in t if x["I"]),None)
    # Initial I is not necessarily invariant through repair; first entry only if it remains true.
    return dict(P0=num(cp["P"]),E0=num(cp["E"]),A=num(cp["A"]),E=num(z["E"]),P=num(z["P"]),doses=doses,p0=bool(p0 and p0[0]["result"]["accepted"]),m0=bool(m0 and m0[0]["result"]["accepted"]),p1=bool(p1["result"]["accepted"]),p1_limits=p1["result"]["limits"],I=invariant(z),first=first,ports=z["ports"],fragments=num(z["fragments"]))
m={k:metrics(r) for k,r in rows.items()}
issues=[]
def check(i,ok,label):
    if not ok: issues.append([i,label])
for c in cfg["cases"]:
    r=rows[c["id"]]; initial=r["initial"]; last=initial; inv_seen=False
    for x in r["trace"]:
        a,b,e=x["pre"],x["post"],x["result"]
        check(1,a==last and account(a)==account(b)==account(initial),[c["id"],x["tick"],e["op"],"ledger"])
        check(1,all(num(b[k])>=0 for k in ["P","E","S","X","Z","drive","Q","Dflow","A","fragments","Fmotor","Fport","basal","deficit"]) and all(num(d)>=0 for d in b["defect"]),[c["id"],"nonnegative"])
        check(1,all(num(b[k])>=num(a[k]) for k in ["fragments","Fmotor","Fport"]),[c["id"],"history"])
        if e["op"] in ("p","m","p1"):
            field,idx=("motor",0) if e["op"]=="m" else ("ports",int(e["op"]=="p1"))
            limits=[k for k,v in [("active",a[field][idx]),("material",num(a["P"])<20),("energy",num(a["E"])<650)] if v]
            good=not limits
            check(1,e["limits"]==limits and num(e["accepted"])==(20 if good else 0) and (b==a if not good else num(a["P"])-num(b["P"])==20 and num(a["E"])-num(b["E"])==650 and b[field][idx]),[c["id"],"repair"])
        if e["op"]=="g":
            d=min(40 if c["signal"] else 0,num(a["P"]),num(a["E"])/10)
            check(1,num(e["accepted"])==d and num(b["A"])-num(a["A"])==d and num(a["P"])-num(b["P"])==d and num(a["E"])-num(b["E"])==10*d,[c["id"],"deposit"])
        if e["op"]=="basal":
            d=min(num(a["E"]),5)
            check(1,num(e["paid"])==d and num(e["deficit"])==5-d and num(a["E"])-num(b["E"])==d,[c["id"],"basal"])
        if e["op"]=="flow":
            d=num(e["dose"]); parts=list(map(num,e["portions"])); caps=list(map(num,e["caps"]))
            expected=[min(F(10),F(t)-num(z)) if active and c["wear"] and c["contact"] else F(10) if active and c["contact"] else F(0) for t,z,active in zip([15,35],a["defect"],a["ports"])]
            check(1,caps==expected and d==min(sum(expected),num(a["X"]),num(a["S"]),num(a["drive"])/2) and sum(parts)==d and parts==[d*z/sum(expected) if sum(expected) else 0 for z in expected] and num(b["E"])-num(a["E"])==10*d and num(a["X"])-num(b["X"])==d and num(a["drive"])-num(b["drive"])==2*d,[c["id"],"flow"])
            for j,t in enumerate([15,35]):
                defect=num(a["defect"][j])+(parts[j] if c["wear"] else 0)
                broken=a["ports"][j] and defect==t
                check(1,defect<=t and b["ports"][j]==(a["ports"][j] and not broken) and num(b["defect"][j])==(0 if broken else defect) and (j in e["broken"])==broken,[c["id"],"fracture",j])
        check(7,x["I"]==invariant(b) and (not inv_seen or x["I"]),[c["id"],"invariant"])
        inv_seen|=x["I"]; last=b
    check(7,last==r["final"] and len([x for x in r["trace"] if x["result"]["op"]=="flow"])==6 and r["replay_exact"],[c["id"],"complete replay"])
    check(7,r["checkpoint"]==[x["post"] for x in r["trace"] if x["tick"]==0][-1],[c["id"],"checkpoint"])
def expect(i,k,**kw):
    for field,val in kw.items(): check(i,m[k][field]==val,[k,field,str(m[k][field]),str(val)])
joint=[k for k in rows if k.startswith("joint-")]
check(2,all(rows[k]["initial"]==rows[joint[0]]["initial"] for k in joint),"matched joint")
for k in joint:
    o=k[-3:]; p=o[0]=="p"; mot=o[0]=="m"; g=o[0]=="g"
    expect(2,k,P0=0,E0=700 if g else 250,A=40 if g else 20,p0=p,m0=mot,doses=[10,5,0,0,0,0] if p else [0]*6,E=370 if p else 220 if mot else 670,I=True,first=2 if p else 0,p1=False)
    check(2,"material" in m[k]["p1_limits"],[k,"p1 material"])
energy=[k for k in rows if k.startswith("energy-")]
check(3,all(rows[k]["initial"]==rows[energy[0]]["initial"] for k in energy),"matched energy")
for k in energy:
    p=k in ("energy-pmg","energy-gpm")
    expect(3,k,P0=20,E0=50,A=40,p0=p,m0=not p,doses=[10,5,0,0,0,0] if p else [0]*6,E=170 if p else 20,I=True,first=2 if p else 0,p1=False)
    check(3,"energy" in m[k]["p1_limits"],[k,"p1 energy"])
for k in ("fixed-pm","fixed-mp","signal-off"):
    p=k!="fixed-mp"
    expect(4,k,A=0,P0=20,E0=450,doses=[10,5,0,0,0,0] if p else [0]*6,E=570 if p else 420,p1=False)
    check(4,"energy" in m[k]["p1_limits"],[k,"p1 energy"])
expect(5,"ample",P0=20,E0=900,A=40,p0=True,m0=True,p1=True,doses=[10,5,10,10,10,5],E=720,P=0,ports=[False,False],I=True,first=6,fragments=100)
for k in ("dry","remote"):
    expect(5,k,doses=[0]*6,p1=True,ports=[True,True],E=220,P=0,I=False,fragments=60)
expect(5,"no-wear",doses=[10,10,20,20,0,0],p1=True,ports=[True,True],E=820,P=0,I=False,fragments=60)
expect(6,"reserved",P0=0,E0=150,A=35,p0=True,m0=True,doses=[10,5,0,0,0,0],E=270,I=True,first=2)
check(8,len(rows)==len(raw["rows"])==18 and all(r["replay_exact"] for r in rows.values()) and raw["environment"]["elapsed_s"]<10 and raw["environment"]["rss_mib"]<128,"resources")
import hashlib
check(8,all(raw["environment"]["hashes"][p]==hashlib.sha256((root/p).read_bytes()).hexdigest() for p in ("run.py","evaluate.py","config.json","protocol.md")),"hashes")
criteria={f"C{i}":not any(x[0]==i for x in issues) for i in range(1,9)}
def enc(o):
    if isinstance(o,F): return str(o) if o.denominator!=1 else o.numerator
    raise TypeError()
print(json.dumps(dict(criteria=criteria,passed=all(criteria.values()),issues=issues,metrics=m,runs=18,replays=sum(r["replay_exact"] for r in rows.values()),environment=raw["environment"]),default=enc,separators=(",",":")))
sys.exit(0 if all(criteria.values()) else 1)
