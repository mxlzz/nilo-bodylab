"""Exact event-composition bank; no spatial mechanics or survival policy."""
import copy, hashlib, json, platform, resource, sys, time
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CFG=json.loads((ROOT/"config.json").read_text())
def encode(x):
    if isinstance(x,F):
        return str(x) if x.denominator!=1 else x.numerator
    if isinstance(x,dict): return {k:encode(v) for k,v in x.items()}
    if isinstance(x,list): return [encode(v) for v in x]
    return x
def initial(c):
    return dict(P=F(c["P"]), E=F(c["E"]), S=500-F(c["E"],10), X=F(c["X"]), Z=F(0), drive=F(c["drive"]), Q=F(0), Dflow=F(0), A=F(0), motor=[False,True], ports=[False,False], defect=[F(0),F(0)], fragments=F(60), Fmotor=F(100), Fport=F(50), basal=F(0), deficit=F(0))
def inv(s):
    return not any(s["ports"]) and (s["P"]<20 or s["E"]<650)
def ledger(s):
    return [s["P"]+20*(sum(s["motor"])+sum(s["ports"]))+s["A"]+s["fragments"],s["E"]/10+s["S"],s["X"]+s["Z"],s["E"]+10*s["X"]+s["drive"]+s["Q"]+s["Dflow"]+s["Fmotor"]+s["Fport"]+sum(s["defect"])]
def debit(s,e):
    s["E"]-=e; s["S"]+=e/10; s["Q"]+=e
def event(s,op,c):
    if op=="g":
        d=min(F(40) if c["signal"] else F(0),s["P"],s["E"]/10)
        s["P"]-=d; s["A"]+=d; debit(s,d*10)
        return dict(op=op,accepted=d,limits=[])
    field,idx=("motor",0) if op=="m" else ("ports",int(op=="p1"))
    limits=[]
    if s[field][idx]: limits.append("active")
    if s["P"]<20: limits.append("material")
    if s["E"]<650: limits.append("energy")
    if not limits:
        s["P"]-=20; debit(s,F(650)); s[field][idx]=True
    return dict(op=op,accepted=F(0 if limits else 20),limits=limits)
def basal(s):
    e=min(s["E"],F(5)); debit(s,e); s["basal"]+=e; s["deficit"]+=5-e
    return dict(op="basal",paid=e,deficit=5-e)
def flow(s,c):
    caps=[min(F(10),F(t)-d) if active and c["wear"] and c["contact"] else F(10) if active and c["contact"] else F(0) for t,d,active in zip([15,35],s["defect"],s["ports"])]
    a=min(sum(caps),s["X"],s["S"],s["drive"]/2)
    portions=[a*k/sum(caps) if sum(caps) else F(0) for k in caps]
    s["E"]+=10*a; s["S"]-=a; s["X"]-=a; s["Z"]+=a; s["drive"]-=2*a
    defects=portions if c["wear"] else [F(0),F(0)]
    s["Dflow"]+=2*a-sum(defects)
    broken=[]
    for i,t in enumerate([15,35]):
        s["defect"][i]+=defects[i]
        if s["ports"][i] and s["defect"][i]==t:
            s["ports"][i]=False; s["fragments"]+=20; s["Fport"]+=s["defect"][i]; s["defect"][i]=F(0); broken.append(i)
    return dict(op="flow",dose=a,portions=portions,broken=broken,caps=caps)
def record(s,op,c,tick):
    pre=copy.deepcopy(s)
    result=basal(s) if op=="basal" else flow(s,c) if op=="flow" else event(s,op,c)
    return dict(tick=tick,pre=pre,result=result,post=copy.deepcopy(s),I=inv(s))
def tail(s,c):
    traces=[]
    for t in range(1,7):
        traces.append(record(s,"basal",c,t))
        if t==3: traces.append(record(s,"p1",c,t))
        traces.append(record(s,"flow",c,t))
    return traces
def run(c):
    s=initial(c); start=copy.deepcopy(s)
    prefix=[record(s,op,c,0) for op in c["order"]]
    checkpoint=copy.deepcopy(s); suffix=tail(s,c)
    replay_state=copy.deepcopy(checkpoint); replay=tail(replay_state,c)
    return dict(id=c["id"],initial=start,checkpoint=checkpoint,trace=prefix+suffix,final=s,replay_exact=(replay==suffix and replay_state==s))
def main():
    t=time.perf_counter()
    rows=[run(c) for c in CFG["cases"]]
    payload=dict(environment=dict(python=sys.version,platform=platform.platform(),rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,elapsed_s=time.perf_counter()-t,hashes={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ["run.py","evaluate.py","protocol.md","config.json"]}),rows=encode(rows))
    print(json.dumps(payload,separators=(",",":"),allow_nan=False))
if __name__=="__main__": main()
