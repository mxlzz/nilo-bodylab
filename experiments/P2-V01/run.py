"""P2-V01: discrete passive material exchange; no 'dead' flag or goal selection."""
import copy,hashlib,json,math,platform,resource,time
from pathlib import Path
from evaluate import evaluate
ROOT=Path(__file__).resolve().parent
C=json.loads((ROOT/"config.json").read_text())
q=C["q"];w=C["work_per_kg"];cap=C["capacity"];b=C["basal"];rc=C["repair_J_per_kg"]
FIELDS=("R","S","P","X","Z","drive","Q","D","ef","fragE","debris","active","normal","bypass","paid","miss","repE","repM","slotflow")
def init(c):
    n=len(c["port_mass"])
    return dict(R=c["R"],S=cap-c["R"],P=c["P"],X=c["X"],Z=0.,drive=c["drive_energy"],Q=0.,D=0.,ef=[0.]*n,fragE=0.,debris=0.,active=[True]*n,normal=0.,bypass=0.,paid=0.,miss=0.,repE=0.,repM=0.,slotflow=[0.]*n)
def pack(s):return [copy.deepcopy(s[k]) for k in FIELDS]
def debit(s,j):
    dm=j/q;s["R"]-=dm;s["S"]+=dm;s["Q"]+=j
def basal(s,sub):
    e=b*C["period"]/sub
    for _ in range(sub):
        j=min(e,max(0.,q*s["R"]));debit(s,j);s["paid"]+=j;s["miss"]+=e-j
def repair(s,c,slot):
    if slot is None:return None
    if s["active"][slot]:return [slot,"active"]
    m=c["port_mass"][slot];cost=rc*m
    limits=[]
    if s["P"]<m-1e-12:limits.append("material")
    if q*s["R"]<cost-1e-12:limits.append("energy")
    if limits:return [slot,*limits]
    s["P"]-=m;debit(s,cost);s["repM"]+=m;s["repE"]+=cost
    s["active"][slot]=True
    assert s["ef"][slot]==0
    return [slot,"repaired"]
def transfer(s,a):
    s["R"]+=a;s["S"]-=a;s["X"]-=a;s["Z"]+=a;s["drive"]-=w*a
def limit(s,d):return max(0.,min(d,s["X"],s["S"],s["drive"]/w))
def bypass(s,requested):
    a=limit(s,requested)
    transfer(s,a);s["D"]+=w*a;s["bypass"]+=a
    return a
def exchange(s,c,contact):
    if not contact:return [0.]*len(c["rate"])
    demands=[]
    for i,rate in enumerate(c["rate"]):
        if not s["active"][i]:
            demands.append(rate if c["decoupled"] else 0.)
        elif c["wear"]>0:
            demands.append(min(rate,max(0.,c["threshold"][i]-s["ef"][i])/(c["wear"]*w)))
        else:demands.append(rate)
    total=sum(demands);a=limit(s,total)
    doses=[a*d/total for d in demands] if total>0 else [0.]*len(demands)
    transfer(s,sum(doses));s["normal"]+=sum(doses)
    for i,f in enumerate(doses):
        e=c["wear"]*w*f if s["active"][i] else 0.
        s["D"]+=w*f-e;s["slotflow"][i]+=f
        if s["active"][i]:
            s["ef"][i]+=e
            if s["ef"][i]>=c["threshold"][i]-1e-12:
                s["fragE"]+=s["ef"][i];s["ef"][i]=0.
                s["active"][i]=False;s["debris"]+=c["port_mass"][i]
    return doses
def step(s,c,t,sub):
    basal(s,sub);pre=s["R"];miss=s["miss"]
    slot=next((e["slot"] for e in c["repair"] if e["tick"]==t),None)
    e=repair(s,c,slot)
    request=next((a["mass"] for a in c["bypass"] if a["tick"]==t),0.)
    a=bypass(s,request) if request else 0.
    contact=t in c["contact"];f=exchange(s,c,contact)
    # Evaluator derives viability from state, never used in dynamics.
    return [t,pre,miss,e,a,f,pack(s)]
def run(c,sub):
    s=init(c);rows=[];saved=None
    for t in range(1,C["duration"]+1):
        rows.append(step(s,c,t,sub))
        if sub==C["subdivisions"][-1] and t==3:saved=(copy.deepcopy(s),copy.deepcopy(rows))
    replay=None
    if saved:
        ss,rr=saved
        for t in range(4,C["duration"]+1):rr.append(step(ss,c,t,sub))
        replay=ss==s and rr==rows
    return dict(type="run",id=c["id"],sub=sub,trace=rows,replay=replay)
def main():
    t=time.perf_counter();rows=[run(c,sub) for c in C["cases"] for sub in C["subdivisions"]]
    verdict=evaluate(C,rows,FIELDS);elapsed=time.perf_counter()-t;rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
    verdict["criteria"]["C9"]=len(rows)==48 and verdict["replays"]==16 and elapsed<10 and rss<128 and platform.python_version_tuple()[:2] in (("3","12"),("3","13"))
    verdict["passed"]=all(verdict["criteria"].values());verdict["H1"]=verdict["passed"]
    sm=dict(type="summary",**verdict,fields=FIELDS,trace_fields=["tick","pre_R","pre_miss","repair","bypass","normal_by_slot","post"],elapsed_s=elapsed,rss_mib=rss,python=platform.python_version(),platform=platform.platform(),sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ("run.py","evaluate.py","config.json","protocol.md")})
    lines=[json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False) for x in [sm]+rows];raw="\n".join(lines)+"\n";(ROOT/"results.jsonl").write_text(raw)
    print("RESULT_SHA256="+hashlib.sha256(raw.encode()).hexdigest(),flush=True)
    for line in lines:print("RESULT_LINE="+line,flush=True)
    if not sm["passed"]:raise SystemExit(1)
if __name__=="__main__":main()
