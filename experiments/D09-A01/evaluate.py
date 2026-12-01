import json,math,sys
from pathlib import Path
OPS=("intake","transfer","convert","basal","repair-p","repair-c")
def near(a,b,t=1e-8):
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def units(s):return 4*(s[0]+s[1]+s[9])+s[2]+s[11]+s[12]
def inventories(s):
    a,b,e,p,c,ma,mb,wa,wb,x,z,d,q=s
    return (p+ma+wa,c+mb+wb,x+z)
def valid(s,initial):return all(type(v)==int and v>=0 for v in s) and max(s[:2])<=1 and max(s[3:5])<=2 and inventories(s)==inventories(initial)
def trap(s,tr):return s[2]==0 and (s[4]==0 or (s[1]==0 and (not tr or (s[0]==0 and s[3]==0))))
def transitions(s,contact,tr,wear):
    a,b,e,p,c,ma,mb,wa,wb,x,z,d,q=s;w=int(wear)
    choices=[(contact and x and d and not a and p,(1,0,0,-w,0,0,0,w,0,-1,1,-1,1)),(tr and a and not b,(-1,1,0,0,0,0,0,0,0,0,0,0,0)),(b and c,(0,-1,3,0,-w,0,0,0,w,0,0,0,1)),(e,(0,0,-1,0,0,0,0,0,0,0,0,0,1)),(p<2 and ma and e,(0,0,-1,1,0,-1,0,0,0,0,0,0,1)),(c<2 and mb and e,(0,0,-1,0,1,0,-1,0,0,0,0,0,1))]
    return {op:tuple(x+y for x,y in zip(s,delta)) for op,(ok,delta) in zip(OPS,choices) if ok}
def renewal(s,tr,wear):
    if min(s[3:5])==0:return False
    u=s
    for op in (OPS if wear else OPS[:4]+("basal","basal")):
        u=transitions(u,True,tr,wear).get(op)
        if u is None:return False
    return u[:5]==s[:5]
def reach(s,tr,wear):
    seen={s};stack=[s];edges=bad=viol=0;basal=renew=False
    while stack:
        u=stack.pop();basal|=u[2]>0;renew|=renewal(u,tr,wear)
        n=transitions(u,True,tr,wear);edges+=len(n)
        bad+=int(not valid(u,s) or units(u)!=units(s))
        for v in n.values():
            viol+=int(trap(u,tr) and not trap(v,tr))
            if v not in seen:seen.add(v);stack.append(v);assert len(seen)<=200000
    return dict(states=len(seen),edges=edges,basal=basal,renewal=renew,violations=viol,bad=bad)
def physical(z,positions,vels,t,grown):
    ids=[["A","B","C"] if grown else ["A","B"]]+([] if grown else [["C"]])+[["D"]]
    if len(z["bodies"])!=len(ids) or not near(z["t"],t) or set(z["pos"])!=set(positions):return False
    ok=all(near(z["pos"][a],p) for a,p in positions.items()) and near(z["P"],[.4,0]) and near(z["L"],0) and all(x["dist"]>=-1e-8 for x in z["contacts"])
    for group,body,v in zip(ids,z["bodies"],vels):
        m=len(group);C=[sum(positions[a][j] for a in group)/m for j in range(2)];I=.025*m+sum(math.dist(positions[a],C)**2 for a in group)
        ok &= near([body["M"],body["I"],body["w"],body["angle"]],[m,I,0,0]) and near(body["C"],C) and near(body["V"],v) and near(body["K"],.5*m*sum(x*x for x in v))
    return ok and near(z["K"],sum(b["K"] for b in z["bodies"]))
def cfg(c):return dict(a=0,b=0,e=2,p=2,c=2,ma=1,mb=1,wa=0,wb=0,x=8,z=0,d=8,q=0,rounds=9,wear=True,transport=True,growth=False,idle=False,remote=False)|c
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()];configs=[cfg(c) for c in json.loads(Path(__file__).with_name("config.json").read_text())]
    C={f"C{i}":True for i in range(1,8)};C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    assert [(r["id"],r["dt"]) for r in rows[1:]]==[(c["id"],dt) for c in configs for dt in (.001,.0005)]
    summary={}
    for r in rows[1:]:
        c=next(x for x in configs if x["id"]==r["id"]);id=c["id"];dt=r["dt"];initial=tuple(c[k] for k in ("a","b","e","p","c","ma","mb","wa","wb","x","z","d","q"));s=initial
        grown=c["growth"] and s[2]>=2;pos={"A":[0,0],"B":[0,-.5],"C":[0,.5],"D":[.7 if c["remote"] else .5,0]};ng=2 if grown else 3
        g=r["growth"];C["C1"] &= g["requested"]==c["growth"] and g["accepted"]==grown and near(g["AC"]["geometric"],0) and near(g["AC"]["native"],0) and physical(g["pre"],pos,[[.1,0]]*3,0,False) and physical(g["post"],pos,[[.1,0]]*ng,0,grown) and g["owner"]=={"A":"body","B":"body","C":"body" if grown else "env","D":"env"} and g["raw_mass"]==int(not grown) and g["structural_import"]==int(grown)
        if grown:s=tuple(v+(-2 if i==2 else 2 if i==12 else 0) for i,v in enumerate(s))
        C["C2"] &= tuple(r["initial"])==initial and tuple(g["before"])==initial and tuple(g["after"])==s and valid(s,initial) and units(s)==units(initial)
        counts={};served=missed=0
        contact=not c["remote"];tr=c["transport"];wear=c["wear"]
        def obscheck(q):
            o=q["obs"];a=q["geometry"];expected=.2 if c["remote"] else 0
            return set(o)=={"touch","reserve_J"} and o["touch"]==contact and near(o["reserve_J"],.025*s[2]) and near(a["AD"]["native"],expected) and near(a["AD"]["geometric"],expected) and near(a["AB"]["native"],0) and near(a["AB"]["geometric"],0) and near(a["relative_speed"],0) and a["adjacent"]==tr
        def events(q,ops):
            nonlocal s,served,missed
            expected=list(ops)
            # Determine repair availability after preceding prescribed operations, independently.
            probe=s
            for op in ops:probe=transitions(probe,contact,tr,wear).get(op,probe)
            if probe[3]<2:
                expected.append("repair-p");probe=transitions(probe,contact,tr,wear).get("repair-p",probe)
            if probe[4]<2:expected.append("repair-c")
            ok=[x["op"] for x in q["events"]]==expected
            for x in q["events"]:
                op=x["op"];n=transitions(s,contact,tr,wear).get(op);ok &= tuple(x["before"])==s and x["accepted"]==(n is not None)
                if n is not None:s=n;counts[op]=counts.get(op,0)+1
                if op=="basal":served+=int(n is not None);missed+=int(n is None)
                ok &= tuple(x["after"])==s and valid(s,initial) and units(s)==units(initial)
            return ok and tuple(q["state"])==s and q["trap"]==trap(s,tr)
        C["C1"] &= obscheck(r["zero"]);C["C2"] &= events(r["zero"],[])
        C["C1"] &= len(r["rounds"])==c["rounds"]
        first_trap=0 if trap(tuple(r["zero"]["state"]),tr) else None
        for i,q in enumerate(r["rounds"],1):
            t=i*.02;ps={a:[p[0]+.1*t,p[1]] for a,p in pos.items()}
            C["C1"] &= q["round"]==i and physical(q["physical"],ps,[[.1,0]]*ng,t,grown) and obscheck(q)
            ops=[] if c["idle"] else list(OPS[:4]) if i<=5 else ["basal"]
            C["C2"] &= events(q,ops)
            if q["trap"] and first_trap is None:first_trap=i
        C["C2"] &= counts==r["opcounts"] and served==r["served"] and missed==r["missed"] and tuple(r["pre_probe_state"])==s and r["pre_probe_trap"]==trap(s,tr)
        q=reach(s,tr,wear);C["C5"] &= q["bad"]==q["violations"]==0 and (not trap(s,tr) or not q["basal"] and not q["renewal"])
        if id in ("remote","depleted-recover"):C["C5"] &= q["basal"] and q["renewal"]
        if id in ("fixed-wear","plastic-wear","port-lost","core-lost","blocked-transport"):C["C5"] &= trap(s,tr) and not q["basal"] and not q["renewal"]
        if id in ("fixed-no-wear","plastic-no-wear","idle"):C["C5"] &= q["basal"] and q["renewal"] and not trap(s,tr)
        m=3 if grown else 2;t=c["rounds"]*.02;ps={a:[p[0]+.1*t,p[1]] for a,p in pos.items()}
        C["C1"] &= physical(r["pre_probe"],ps,[[.1,0]]*ng,t,grown)
        F=.2 if not c["idle"] and s[2]>=1 else 0.
        C0=[0,0 if grown else -.25];delta=[pos["D"][j]-C0[j] for j in range(2)];distance=math.hypot(*delta);unit=[v/distance for v in delta];acc=[-F*v/m for v in unit];accd=[F*v for v in unit];T=.1
        W=.5*F*F*(1+1/m)*T*(T+dt);kgain=.5*F*F*(1+1/m)*T*T;heat=.025-W if F else 0;expected_res=kgain-W
        endpos={};vels=[]
        for a,p in ps.items():
            a0=accd if a=="D" else [0,0] if a=="C" and not grown else acc
            endpos[a]=[p[j]+([.1,0][j])*T+.5*a0[j]*T*(T+dt) for j in range(2)]
        vels=[[.1+acc[0]*T,acc[1]*T]]+([] if grown else [[.1,0]])+[[.1+accd[0]*T,accd[1]*T]]
        p=r["probe"];final=tuple(v-int(F>0) if i==2 else v for i,v in enumerate(s))
        C["C1"] &= physical(p["final"],endpos,vels,t+T,grown) and all(r[k]<=1e-8 for k in ("maxerr","maxP","maxL","maxpen"))
        C["C3"] &= near(p["F"],F) and near(p["unit"],unit) and near(p["distance"],distance) and near(p["work"],W) and near(p["heat"],heat) and tuple(p["state"])==final and p["trap"]==trap(final,tr) and valid(final,initial) and r["minbudget"]>=0 and near(r["residual"],expected_res) and r["maxE"]<=(.000004 if dt==.001 else .000002)
        if id in ("fixed-wear","plastic-wear"):
            C["C4"] &= [counts.get(op,0) for op in OPS]==[3,3,3,7 if grown else 9,1,1] and s==(0,0,0,0,0,0,0,3,3,5,3,5,15+int(grown)*2+int(not grown)*2) and missed==(2 if grown else 0) and first_trap==(7 if grown else 9)
        elif id in ("fixed-no-wear","plastic-no-wear"):
            C["C4"] &= [counts.get(op,0) for op in OPS]==[5,5,5,9,0,0] and s[2]==(6 if grown else 8) and s[3:9]==(2,2,1,1,0,0) and s[9:12]==(3,5,3) and missed==0 and F==.2
        elif id=="idle":C["C4"] &= not counts and s==initial and F==0
        elif id in ("depleted-recover","repairable"):
            C["C4"] &= counts.get("intake")==counts.get("transfer")==counts.get("convert")==counts.get("basal")==1 and counts.get("repair-p")==counts.get("repair-c")== (2 if id=="repairable" else 1) and s[2:7]==(0,1,1,0 if id=="repairable" else 1,0 if id=="repairable" else 1) and not trap(s,tr) and missed==0
        elif id in ("remote","port-lost"):C["C4"] &= not counts and missed==1 and trap(s,tr)==(id=="port-lost")
        elif id=="core-lost":C["C4"] &= counts=={"intake":1,"transfer":1} and s[1]==1 and missed==1
        elif id=="blocked-transport":C["C4"] &= counts=={"intake":1} and s[0]==1 and s[1]==0 and missed==1
        summary[id,dt]=dict(id=id,dt=dt,grown=grown,body_mass=m,counts=counts,served=served,missed=missed,first_trap=first_trap,pre_probe=s,final=final,reach=q,F=F,work=p["work"],residual=r["residual"],maxE=r["maxE"],t=p["final"]["t"],displacement=[p["final"]["bodies"][0]["C"][j]-r["pre_probe"]["bodies"][0]["C"][j] for j in range(2)])
    for c in configs:
        id=c["id"]
        if summary[id,.001]["F"]:C["C3"] &= near(summary[id,.001]["residual"],2*summary[id,.0005]["residual"],1e-9)
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]];C["C7"]=len(times)==2 and all(t<=10 and rss<=131072 for t,rss in times)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=list(summary.values()),timing=times),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
