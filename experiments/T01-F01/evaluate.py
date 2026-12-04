"""Scalar references independent of adapter/fixture imports."""
import base64,gzip,hashlib,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
IDS="horizontal vertical occluded-a occluded-b far absent sensor-off low-reserve disabled zero-command uncoupled saturated reverse".split()
def near(a,b,tol=1e-8):
    if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(near(x,y,tol) for x,y in zip(a,b))
    return math.isfinite(a) and abs(a-b)<=tol
def read(p):return Path(p).read_bytes()
def cap(p,t,m):
    x,y=Path(p).read_text().split();return float(x)<=t and int(y)<=m
def main():
    raw,replay,t1,t2,orig,origrep,sub,subrep,ov,sv,*times=sys.argv[1:]
    rows=[json.loads(l) for l in read(raw).splitlines()];C={f"C{i}":True for i in range(1,8)};seen={};summ=[]
    for r in rows:
        k,dt=r["id"],r["dt"];seen[k,dt]=r
        ini=r["initial"];fin=r["final"];z0=ini["physical"];z1=fin["physical"]
        reason={"disabled":"disabled","zero-command":"no-command","uncoupled":"uncoupled","low-reserve":"reserve"}.get(k)
        F=0 if reason else (-1 if k=="reverse" else 1)
        req=2 if k=="saturated" else -1 if k=="reverse" else 0 if k=="zero-command" else 1
        E0=1 if k=="low-reserve" else 4;E1=E0-4 if F else E0
        bx=-3. if k=="uncoupled" else -2.
        vert=k=="vertical";origin=[.25,.25,0.] if vert else [.5,0.,0.]
        rg0=None if k in ("far","absent","sensor-off") else .75 if vert else .3 if k.startswith("occluded") else .5
        for obs,ray,t in ((r["obs0"],r["ray0"],0),(r["obs1"],r["ray1"],.2)):
            shift=F*t*(t+dt)/4;rg=None if rg0 is None else rg0-shift
            C["C1"] &= near(ray["origin"],[origin[0]+shift,origin[1],0.]) and near(ray["axis"],[1.,0.,0.]) and (obs["range_m"] is None if rg is None else obs["range_m"] is not None and near(obs["range_m"],rg))
            C["C2"] &= set(obs)=={"range_m","velocity_body_m_s","reserve_J"} and near(obs["velocity_body_m_s"],[F*t/2,0.]) and near(obs["reserve_J"],.025*(E0 if t==0 else E1))
        C["C3"] &= r["reason"]==reason and r["request"]==req and r["clipped"]==max(-1,min(1,req)) and r["force"]==F and len(r["trace"])==round(.2/dt)
        lastW=0.;prev=z0
        for i,q in enumerate(r["trace"],1):
            t=i*dt;z=q["z"];a,b=z["bodies"][:2];ax=F*t*(t+dt)/4;bd=-F*t*(t+dt)/6
            C["C1"] &= near(a["M"],2) and near(a["I"],.175) and near(b["M"],3) and near(b["I"],.575)
            C["C3"] &= near(z["t"],t) and near(a["C"],[ax,0.]) and near(b["C"],[bx+bd,0.]) and near(a["V"],[F*t/2,0.]) and near(b["V"],[-F*t/3,0.]) and all(near(bo[x],0.) for bo in (a,b) for x in ("w","angle")) and near(z["P"],[0.,0.]) and near(z["L"],0.) and not z["contacts"] and (not F or math.dist(a["C"],b["C"])<2.2) and q["applied"]==[F,0.,0.,-F,0.,0.]+[0.]*(len(q["applied"])-6)
            C["C3"] &= all(near(p,[z0["pos"][n][0]+(ax if n.startswith("A") else bd if n.startswith("B") else 0.),z0["pos"][n][1]]) for n,p in z["pos"].items())
            W=5*F*F*t*(t+dt)/12;K=5*F*F*t*t/12;esc=(.1 if F else 0)-2*W
            measured=F*((a["C"][0]-prev["bodies"][0]["C"][0])-(b["C"][0]-prev["bodies"][1]["C"][0]))
            C["C4"] &= near(q["work"],W-lastW) and near(q["work"],measured) and near(q["escrow"],esc) and q["escrow"]>=0 and near(q["heat"],W) and near(z["K"],K) and q["E"]==E1 and near(.025*E1+q["escrow"]+q["heat"]+z["K"]-.025*E0,K-W)
            lastW=W;prev=z
        residual=.025*E1+r["heat"]+z1["K"]-.025*E0
        C["C4"] &= near(r["work"],lastW) and near(r["heat"],(.1 if F else 0)-lastW) and r["escrow"]==0 and abs(residual)<= (.0001 if dt==.001 else .00005) and fin["states"]["A"]["E"]==E1 and all(fin["states"][a]["Q"]==ini["states"][a]["Q"] and fin["states"][a]["nodes"]==ini["states"][a]["nodes"] for a in ("A","B")) and fin["stock"]==ini["stock"] and fin["topology"]==ini["topology"]
        summ.append(dict(id=k,dt=dt,range0=r["obs0"]["range_m"],range1=r["obs1"]["range_m"],F=F,work=r["work"],heat=r["heat"],residual=residual,dx=z1["bodies"][0]["C"][0]))
    for dt in (.001,.0005):
        a,b=[seen[k,dt] for k in ("occluded-a","occluded-b")]
        C["C2"] &= all(a[n]==b[n] for n in ("obs0","obs1","request","force")) and all(seen[k,dt][n]==seen["absent",dt][n] for k in ("far","sensor-off") for n in ("obs0","obs1"))
    for k in IDS:
        a,b=[x for x in summ if x["id"]==k];C["C4"] &= near(a["residual"],2*b["residual"])
    m=json.loads((ROOT/"results/T01-C01/manifest.json").read_text())
    paths=m.get("raw_files") or ["results/T01-C01/raw.jsonl.gz.b64"]
    arch=gzip.decompress(base64.b64decode("".join((ROOT/p).read_text().strip() for p in paths)))
    h=hashlib.sha256(arch).hexdigest();same=read(orig)==read(origrep)==read(sub)==read(subrep)
    historical=read(orig)==arch
    C["C5"]=h==m["raw_sha256"] and same and historical and all(json.loads(read(p))["pass_all"] for p in (ov,sv))
    C["C6"]=len(rows)==26 and set(seen)=={(k,d) for k in IDS for d in (.001,.0005)} and read(raw)==read(replay)
    C["C7"]=all(cap(p,15,262144) for p in (t1,t2)) and all(cap(p,30,262144) for p in times[:4]) and all(cap(p,10,131072) for p in times[4:])
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summ,archive_sha=h,baseline_sha=hashlib.sha256(read(orig)).hexdigest(),same_host_exact=same,historical_exact=historical),sort_keys=True))
    return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
