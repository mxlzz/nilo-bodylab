"""Frozen archive ray geometry and continuation sizing. No native imports."""
import base64,gzip,hashlib,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
R=.25;TOL=1e-8
def dist(a,b):return math.dist(a,b)
def add(a,b):return [x+y for x,y in zip(a,b)]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def mul(k,a):return [k*x for x in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def groups(r):
    recipe=r["recipe"];z=r["physical"]
    return {n:(g["key"],z["bodies"][i]) for i,g in enumerate(recipe) for n,_ in g["members"]}
def rays(r,obs):
    z=r["physical"];g=groups(r);theta=g["AP"][1]["angle"]
    axis=[-math.sin(theta),math.cos(theta)]
    origin=add(z["pos"]["AP"],mul(R,axis))
    private=obs["private"];public=obs["public"]
    ok=(dist(private["origin"],origin+[0.])<=TOL and dist(private["axis"],axis+[0.])<=TOL and set(public)=={"range_m","velocity_body_m_s","reserve_J"} and public["range_m"] is None)
    hits=[];amb=[]
    for n,pos in z["pos"].items():
        if g[n][0]==g["AP"][0]:continue
        v=sub(pos,origin);b=dot(v,axis);disc=b*b-(dot(v,v)-R*R)
        if abs(disc)<=1e-12:
            if b>=-TOL:amb.append(n)
        if disc<0:continue
        roots=(b-math.sqrt(disc),b+math.sqrt(disc))
        if any(abs(t)<=TOL for t in roots):amb.append(n)
        ts=[t for t in roots if t>=0]
        if ts:hits.append((min(ts),n))
    hits.sort();d=hits[0][0] if hits else None
    tied=[n for t,n in hits if d is not None and abs(t-d)<=TOL]
    raw=private["raw"];hit=private["hit"]
    # Conservative ambiguity classification; no positive proof when any forward tangent/zero root.
    if not amb:
        ok &= (raw<0 and hit is None) if d is None else (abs(raw-d)<=TOL and hit in tied)
    kind="ambiguous" if amb else "absent" if d is None else "in-range" if d<=1 else "overrange"
    return dict(ok=bool(ok),kind=kind,raw=raw,hit=hit,analytic=d,tied=tied,ambiguous=sorted(set(amb)),owner=r["topology"]["owners"].get(hit),group=g[hit][0] if hit in g else None,grown=any(gp[0]=="A" for n,gp in g.items() if n=="R"),latched=g.get("T",(None,None))[0]=="A")
def clearance(p,v,t=.24):
    vv=dot(v,v);u=0. if vv==0 else max(0.,min(t,-dot(p,v)/vv))
    return dist(add(p,mul(u,v)),[0.,0.])
def sizing(r,dt):
    p=r["payload"];n=p["native"]["record"];z=n["physical"];g=groups(n);pos=z["pos"];s=n["states"]["A"];m=p["remodel"];a=p["actuator"]
    checks={"cut":n["step"]==round(.56/dt),"settled":m["phase"]==a["phase"]=="settled" and m["escrow"]==a["escrow"]==0 and m["decision"]=="accepted","partition":g["R"][0]==g["T"][0]==g["AP"][0]=="A" and g["S"][0]!="A" and not n["fracture"]["connected"],"E0":s["E"]==0,"nodes":all(s["nodes"][k]==dict(fuel=0,integrity=2,precursor=2,waste=0) for k in ("AP","AC")),"stock":min(n["stock"]["x"],n["stock"]["d"])>=4,"angular":all(abs(b["w"])<=TOL for b in z["bodies"]),"axial":abs(g["AP"][1]["V"][0])<=TOL}
    v=g["AP"][1]["V"];old=g["donor"][1];witness={}
    others=[k for k in pos if k!="donor"]
    # Exclude same rigid group, compare all other existing pairs after carrier removal.
    pair_min=min(clearance(sub(pos[k],pos[l]),sub(g[k][1]["V"],g[l][1]["V"])) for i,k in enumerate(others) for l in others[i+1:] if g[k][0]!=g[l][0])
    checks["other_clearance"]=pair_min>=.5-TOL
    for kind,gap in (("local",.5),("remote",.75)):
        q=add(pos["AP"],[-gap,0.])
        gaps={k:clearance(sub(pos[k],q),sub(g[k][1]["V"],v)) for k in others}
        checks[kind]=abs(gaps["AP"]-gap)<=TOL and all(t>.5+TOL for k,t in gaps.items() if k!="AP")
        witness[kind]=dict(center=q,velocity=v,clearance=gaps,dP=sub(v,old["P"]),dK=.5*dot(v,v)-old["K"],dL=cross(q,v)-old["L"])
    return dict(dt=dt,checks=checks,pass_all=all(checks.values()),old=dict(position=pos["donor"],body=old),stock=n["stock"],E=s["E"],pair_min=pair_min,witness=witness)
def main():
    raw=Path(sys.argv[1])
    b=gzip.decompress(base64.b64decode((ROOT/"results/T01-J04-R01/raw.json.gz.b64").read_text().strip(),validate=True))
    assert len(b)==49801 and hashlib.sha256(b).hexdigest()=="0e73884be39a47bdce0c0460150efd498d84211cdbea3bca7890ac46da076fa0"
    j=json.loads(b);assert j["criteria"]==dict(C1=True,C2=True,C3=True,C4=True) and len(j["cases"])==8
    h=hashlib.sha256();rows=[];size=[]
    with raw.open("rb") as f:
        for line in f:
            h.update(line);r=json.loads(line);key=[r["id"],r["dt"]]
            rows.append(dict(key=key,step=0,**rays(r["initial"]["native"],r["observation0"])))
            for q in r["baseline"]["rounds"]:rows.append(dict(key=key,step=q["step"],**rays(q["pre"],q["observation"])))
            if r["id"]=="grown-plus":
                q=next(q for q in r["checkpoints"] if q["cut"]==round(.56/r["dt"]))
                assert q["fresh"] and q["native_exact"] and q["all_equal"]
                size.append(sizing(q["checkpoint"],r["dt"]))
            del r,q
    assert h.hexdigest()=="b0641bde0aa3fbd50426a5d348561e3793ad27ca44911159cc1379b156a6069d" and len(rows)==682 and len(size)==2
    counts={k:sum(x["kind"]==k for x in rows) for k in ("ambiguous","absent","in-range","overrange")}
    print(json.dumps(dict(C1=True,C2=all(x["ok"] for x in rows),C3=all(x["pass_all"] for x in size),counts=counts,positive_negative_strata=counts["in-range"]>0 and counts["absent"]+counts["overrange"]>0,rows=rows,sizing=size),sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
