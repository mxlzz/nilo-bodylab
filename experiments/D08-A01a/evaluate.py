import hashlib,json,sys
from pathlib import Path
OPS=("intake","convert","basal","repair-p","repair-c")
def inv(s):return (2+sum(s[2:8]),4*(s[0]+s[6])+s[1]+s[8]+s[9])
def valid(s):return len(s)==10 and all(type(v)==int and v>=0 for v in s) and s[0]<=2 and max(s[2:4])<=2
def T(s,bypass):return not s[1] and (not s[3] or (not s[0] and not s[2] and not bypass))
def edges(s,flags):
    access,wear,bypass=flags;r,e,p,c,m,w,x,z,d,q=s
    options=[
        (access and x and d and r<2 and (p or bypass),(1,0,-int(wear and p>0),0,0,int(wear and p>0),-1,1,-1,1)),
        (r and c,(-1,3,0,-int(wear),0,int(wear),0,0,0,1)),
        (e,(0,-1,0,0,0,0,0,0,0,1)),
        (p<2 and m and e,(0,-1,1,0,-1,0,0,0,0,1)),
        (c<2 and m and e,(0,-1,0,1,-1,0,0,0,0,1))]
    return {op:tuple(a+b for a,b in zip(s,delta)) for op,(ok,delta) in zip(OPS,options) if ok}
def replay(start,seq,flags):
    s=tuple(start)
    for op in seq:
        s=edges(s,flags).get(op)
        if s is None:return None
    return s
def cycle(s,flags):
    if not min(s[2:4]):return False
    seq=OPS if flags[1] else ("intake","convert","basal","basal","basal")
    z=replay(s,seq,flags)
    return z is not None and z[:4]==s[:4]
def check(q):
    start=tuple(q["start"]);flags=q["flags"];seen={start};stack=[start];count=traps=0;bad=viol=0;basal=renew=False
    while stack:
        s=stack.pop();n=edges(s,flags);count+=len(n);b=T(s,flags[2]);traps+=int(b);cy=cycle(s,flags);basal|=s[1]>0;renew|=cy
        bad+=int(not valid(s) or inv(s)!=inv(start));viol+=int(b and (s[1]>0 or cy));viol+=sum(b and not T(y,flags[2]) for y in n.values())
        for y in n.values():
            if y not in seen:
                seen.add(y);stack.append(y)
                assert len(seen)<=200000
    digest=hashlib.sha256(json.dumps(sorted(seen),separators=(",",":")).encode()).hexdigest()
    ok=q["states"]==len(seen) and q["edges"]==count and q["sha256"]==digest and q["traps"]==traps and q["bad"]==bad==0 and q["violations"]==viol==0 and q["basal"]==basal and q["renewal"]==renew and q["initial_trap"]==T(start,flags[2])
    if basal:
        w=replay(start,q["basal_path"],flags);ok &= w is not None and w[1]>0
    else:ok &= q["basal_path"] is None
    if renew:
        w=q["renewal_witness"];a=replay(start,w["path"],flags);b=replay(a,w["cycle"],flags) if a is not None else None;ok &= a is not None and cycle(a,flags) and b is not None and b[:4]==a[:4] and w["cycle"]==list(OPS if flags[1] else ("intake","convert","basal","basal","basal"))
    else:ok &= q["renewal_witness"] is None
    return ok,bad==0,viol==0 and (not T(start,flags[2]) or not basal and not renew)
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()][1:];cfg=json.loads(Path(__file__).with_name("config.json").read_text());assert [r["id"] for r in rows]==[c["id"] for c in cfg]
    C={f"C{i}":True for i in range(1,8)}
    expected={"depleted-intact":(True,True,False),"remote":(False,False,False),"both-lost":(False,False,True),"port-lost":(False,False,True),"core-lost":(False,False,True),"repairable":(True,True,False),"material-exhausted":(True,False,False),"no-supply":(False,False,False),"partial-recover":(True,True,False),"port-bypass":(True,True,False),"core-bypass":(False,False,True)}
    summary={}
    def triple(q):return (q["basal"],q["renewal"],q["initial_trap"])
    for r,c in zip(rows,cfg):
        id=r["id"];p=dict(r=0,e=0,p=1,c=1,m=2,w=0,x=3,z=0,d=3,q=0,contact=True,wear=True,bypass=False)|c
        start=tuple(p[k] for k in ("r","e","p","c","m","w","x","z","d","q"));flags=[p["contact"],p["wear"],p["bypass"]];z=start
        C["C1"] &= tuple(r["initial"])==start and r["flags"]==flags and valid(start)
        for e in r["trace"]:
            n=edges(z,flags).get(e["op"]);C["C1"] &= tuple(e["before"])==z and e["accepted"]==(n is not None)
            z=z if n is None else n;C["C1"] &= tuple(e["after"])==z and valid(z) and inv(z)==inv(start)
        C["C1"] &= tuple(r["final"])==z
        qs=r["queries"];wanted={"initial":(start,flags)}
        if id=="remote":wanted["max-access"]=(start,[True,flags[1],flags[2]])
        if id=="no-supply":
            a=list(start);a[6]=a[8]=3;wanted["resupply"]=(tuple(a),flags)
        if id=="material-exhausted":wanted["after-basal"]=(z,flags);C["C3"] &= [e["op"] for e in r["trace"]]==["basal","basal"] and triple(qs["after-basal"])==(False,False,True)
        if id.startswith("aging"):
            C["C5"] &= len(r["rounds"])==7 and [rr["round"] for rr in r["rounds"]]==list(range(1,8)) and [e for rr in r["rounds"] for e in rr["events"]]==r["trace"]
            current=start
            for i,rr in enumerate(r["rounds"]):
                ops=[] if id=="aging-idle" else list(OPS if i<5 else ("basal",))
                C["C5"] &= [e["op"] for e in rr["events"]]==ops
                for e in rr["events"]:current=edges(current,flags).get(e["op"],current)
                C["C5"] &= tuple(rr["state"])==current and rr["trap"]==T(current,flags[2])
            wanted["round3"]=(tuple(r["rounds"][2]["state"]),flags);wanted["final"]=(z,flags)
            if id=="aging-wear":
                C["C5"] &= z==(0,0,0,0,0,6,5,3,5,15) and triple(qs["round3"])==(True,False,False) and triple(qs["final"])==(False,False,True) and r["rounds"][0]["state"][:5]==[0,0,2,2,0] and r["rounds"][1]["state"][:5]==[0,2,1,1,0] and r["rounds"][2]["state"][:5]==[0,4,0,0,0]
            elif id=="aging-no-wear":C["C5"] &= z==(0,8,2,2,2,0,3,5,3,17) and triple(qs["final"])==(True,True,False)
            else:C["C5"] &= z==start and triple(qs["final"])==(True,True,False)
        C["C2"] &= set(qs)==set(wanted)
        for key,q in qs.items():
            C["C2"] &= tuple(q["start"])==wanted[key][0] and q["flags"]==wanted[key][1]
            a,b,d=check(q);C["C2"] &= a;C["C1"] &= b;C["C4"] &= d
        if id in expected:C["C3"] &= triple(qs["initial"])==expected[id]
        if id=="remote":C["C3"] &= triple(qs["max-access"])==(True,True,False)
        if id=="no-supply":C["C3"] &= triple(qs["resupply"])==(True,True,False)
        if id in ("core-lost","core-bypass"):C["C4"] &= "intake" in edges(start,flags)
        summary[id]=dict(final=z,queries={k:{a:q[a] for a in ("states","edges","basal","renewal","initial_trap","basal_path","renewal_witness","traps","sha256")} for k,q in qs.items()})
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C["C7"]=len(times)==2 and all(t<=10 and rss<=131072 for t,rss in times)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summary,timing=times),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
