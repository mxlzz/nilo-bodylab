"""Preregistered direct scalar field updates vs frozen D09 independent delta evaluator."""
import copy,importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("d09_eval",ROOT/"D09-A01"/"evaluate.py")
ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
OPS=("intake","transfer","convert","basal","repair-p","repair-c")
CASES=[
 dict(id="wear",wear=True),
 dict(id="no-wear",wear=False),
 dict(id="wear-paid",wear=True,drain=True),
 dict(id="depleted",wear=True,E=0,rounds=1),
 dict(id="remote",wear=True,E=0,A=False),
 dict(id="failed",wear=True,E=0,integrity=0),
 dict(id="repairable",wear=True,E=3,integrity=0,rounds=1),
 dict(id="competition",wear=False,x=3,B=True,rounds=2),
]
def node(i):
    return dict(fuel=0,integrity=i,precursor=1,waste=0)
def owner(e,i):
    return dict(p=node(i),c=node(i),E=e,Q=0)
def state(o,d):
    p,c=o["p"],o["c"]
    return (p["fuel"],c["fuel"],o["E"],p["integrity"],c["integrity"],
            p["precursor"],c["precursor"],p["waste"],c["waste"],
            d["x"],d["z"],d["d"],o["Q"])
def totals(s,d):
    n=[o[k] for o in s.values() for k in ("p","c")]
    return (4*(sum(p["fuel"] for p in n)+d["x"])+d["d"]+sum(o["E"]+o["Q"] for o in s.values()),
            d["x"]+d["z"],tuple(p["integrity"]+p["precursor"]+p["waste"] for p in n))
def valid(s,d,initial):
    for o in s.values():
        assert all(type(v)==int and v>=0 for v in (o["E"],o["Q"]))
        for k in ("p","c"):
            n=o[k]
            assert all(type(v)==int and v>=0 for v in n.values())
            assert n["fuel"]<=1 and n["integrity"]<=2
    assert all(type(v)==int and v>=0 for v in d.values())
    assert totals(s,d)==initial
def direct(o,d,op,touch,wear):
    p,c=o["p"],o["c"]
    if op=="intake" and touch and p["integrity"]>0 and p["fuel"]==0 and d["x"]>0 and d["d"]>0:
        p["fuel"]=1;d["x"]-=1;d["z"]+=1;d["d"]-=1;o["Q"]+=1
        if wear:p["integrity"]-=1;p["waste"]+=1
    elif op=="transfer" and p["fuel"]==1 and c["fuel"]==0:
        p["fuel"]=0;c["fuel"]=1
    elif op=="convert" and c["fuel"]==1 and c["integrity"]>0:
        c["fuel"]=0;o["E"]+=3;o["Q"]+=1
        if wear:c["integrity"]-=1;c["waste"]+=1
    elif op=="basal" and o["E"]>0:
        o["E"]-=1;o["Q"]+=1
    elif op in ("repair-p","repair-c"):
        n=o[op[-1]]
        if n["integrity"]>=2 or n["precursor"]==0 or o["E"]==0:return False
        n["precursor"]-=1;n["integrity"]+=1;o["E"]-=1;o["Q"]+=1
    else:return False
    return True
def case(c):
    name=c["id"];wear=c["wear"];x=c.get("x",8)
    s=dict(A=owner(c.get("E",2),c.get("integrity",2)),B=owner(0,2))
    d=dict(x=x,z=0,d=x)
    initial=totals(s,d);valid(s,d,initial)
    counts={k:{op:0 for op in OPS} for k in s};deficits={k:[] for k in s}
    rows=[];trap_at=None;drains=0
    for i in range(1,c.get("rounds",12)+1):
        traces=[]
        for k,o in s.items():
            touch=c.get(k,k=="A")
            for op in OPS:
                pre=state(o,d);expected=ref.transitions(pre,touch,True,wear).get(op)
                ok=direct(o,d,op,touch,wear);post=state(o,d)
                assert ok==(expected is not None) and post==(expected if ok else pre),(name,i,k,op,pre,post,expected)
                valid(s,d,initial)
                counts[k][op]+=int(ok)
                if op=="basal" and not ok:deficits[k].append(i)
                traces.append([k,op,ok,post])
        if i==1 and c.get("drain"):
            assert s["A"]["E"]>=2
            s["A"]["E"]-=2;s["A"]["Q"]+=2;drains+=1
            valid(s,d,initial);traces.append(["A","paid-drain",True,state(s["A"],d)])
        if trap_at is None and ref.trap(state(s["A"],d),True):trap_at=i
        rows.append(dict(round=i,trace=traces,A=state(s["A"],d),B=state(s["B"],d)))
    a=state(s["A"],d);b=state(s["B"],d)
    # Exact final-state enumeration: grant access and remove competitor; separate resupply if empty.
    reach={}
    for k,o in s.items():
        v=state(o,d);q=ref.reach(v,True,wear)
        assert q["bad"]==q["violations"]==0
        reach[k]={"finite":q}
        if d["x"]==0 or d["d"]==0:
            v=list(v);v[9]=v[11]=8
            q=ref.reach(tuple(v),True,wear)
            assert q["bad"]==q["violations"]==0
            reach[k]["resupply"]=q
    q=reach["A"]["finite"];n=counts["A"];df=deficits["A"]
    if name=="wear":
        assert n["intake"]==n["convert"]==3 and a[:7]==(0,0,0,0,0,0,0) and d["x"]==5 and trap_at==9 and df==[10,11,12] and not q["basal"] and not q["renewal"]
    elif name=="no-wear":
        assert n["intake"]==n["convert"]==8 and a[2:5]==(14,2,2) and not df and trap_at is None and reach["A"]["resupply"]["basal"]
    elif name=="wear-paid":
        assert n["intake"]==n["convert"]==3 and a[:7]==(0,0,0,0,0,0,0) and drains==1 and trap_at==7 and df==list(range(8,13)) and not q["basal"] and not q["renewal"]
    elif name=="depleted":
        assert n["convert"]==n["basal"]==1 and a[2:7]==(0,2,2,0,0) and trap_at is None and q["basal"]
    elif name=="remote":
        assert not any(n.values()) and a[2:5]==(0,2,2) and d["x"]==8 and q["basal"] and q["renewal"] and trap_at is None
    elif name=="failed":
        assert not any(n.values()) and a[2:7]==(0,0,0,1,1) and d["x"]==8 and trap_at==1 and not q["basal"] and not q["renewal"]
    elif name=="repairable":
        assert n["basal"]==n["repair-p"]==n["repair-c"]==1 and a[2:7]==(0,1,1,0,0) and trap_at is None and q["basal"]
    elif name=="competition":
        assert n["intake"]==2 and counts["B"]["intake"]==1 and d==dict(x=0,z=3,d=0) and a[2]==6 and b[2]==1 and trap_at is None and reach["A"]["resupply"]["basal"] and reach["B"]["resupply"]["basal"]
    if name in ("wear","wear-paid","failed"):
        # Algebraic closure: E=0 and converter integrity=0, independent of x,d.
        assert a[2]==a[4]==0
    return dict(id=name,config=c,initial=initial,rows=rows,counts=counts,deficits=deficits,terminal_round=trap_at,drains=drains,final={"A":a,"B":b,"stock":d},reach=reach)
def main():
    rows=[case(c) for c in CASES]
    print(json.dumps(dict(criteria={"C1":True,"C2":True,"C3":True,"C4":True},cases=rows),sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
