import ast,copy,json,math,sys
from pathlib import Path
def near(a,b,t=1e-8):
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def units(s):return 4*(sum(n["fuel"] for n in s["nodes"].values())+s["x"])+s["E"]+s["d"]+s["Q"]
def valid(s,i):
    return set(s["nodes"])==set(i["nodes"]) and all(type(v)==int and v>=0 for k,v in s.items() if k!="nodes") and s["x"]+s["z"]==i["x"]+i["z"] and all(all(type(v)==int and v>=0 for v in n.values()) and n["fuel"]<=1 and n["integrity"]<=2 and n["integrity"]+n["precursor"]+n["waste"]==sum(i["nodes"][a][k] for k in ("integrity","precursor","waste")) for a,n in s["nodes"].items()) and units(s)==units(i)
def cfg(c):return dict(rounds=6,x=8,E=0,wear=False,precursor=2,enabled=True,probe=True)|c
def initial(c,roles):
    return dict(nodes={a:dict(fuel=0,integrity=2 if role in ("port","converter") else 0,precursor=c["precursor"] if role in ("port","converter") else 0,waste=0) for a,role in roles.items()},x=c["x"],z=0,d=c["x"],E=c["E"],Q=0)
def reference(s,roles,links,touch,wear,enabled):
    before_state=copy.deepcopy(s);n=s["nodes"];I=[];P=[];A=[];C=[];R=[];B=None
    w=int(wear)
    if enabled:
        for a in sorted(roles):
            if roles[a]!="port":continue
            ok=bool(touch[a] and n[a]["integrity"] and not n[a]["fuel"] and s["x"] and s["d"]);I.append([a,ok])
            if ok:
                s["x"]-=1;s["z"]+=1;s["d"]-=1;s["Q"]+=1;n[a]["fuel"]+=1;n[a]["integrity"]-=w;n[a]["waste"]+=w
        f={a:x["fuel"] for a,x in n.items()};P=[[a,b] for a,b in links if f[a]==1 and f[b]==0]
        outgoing={a:0 for a in n};incoming={a:0 for a in n}
        for a,b in P:
            if outgoing[a]<f[a] and incoming[b]<1-f[b]:
                A.append([a,b]);outgoing[a]+=1;incoming[b]+=1
        for a in n:n[a]["fuel"]=f[a]-outgoing[a]+incoming[a]
        for a in sorted(roles):
            if roles[a]!="converter":continue
            ok=bool(n[a]["fuel"] and n[a]["integrity"]);C.append([a,ok])
            if ok:n[a]["fuel"]-=1;n[a]["integrity"]-=w;n[a]["waste"]+=w;s["E"]+=3;s["Q"]+=1
        B=bool(s["E"])
        if B:s["E"]-=1;s["Q"]+=1
    for a in sorted(roles):
        if roles[a] not in ("port","converter") or n[a]["integrity"]>=2:continue
        ok=bool(n[a]["precursor"] and s["E"]);R.append([a,ok])
        if ok:n[a]["precursor"]-=1;n[a]["integrity"]+=1;s["E"]-=1;s["Q"]+=1
    return dict(before=before_state,intake=I,proposals=P,accepted=A,converts=C,basal=B,repairs=R,after=copy.deepcopy(s))
def physical(z,pos,vels,t,ids,P,L):
    if not near(z["t"],t) or set(z["pos"])!=set(pos) or len(z["bodies"])!=2:return False
    ok=all(near(z["pos"][a],p) for a,p in pos.items()) and near(z["P"],P) and near(z["L"],L) and all(x["dist"]>=-1e-8 for x in z["contacts"])
    for group,body,v in zip((ids,["donor"]),z["bodies"],vels):
        m=len(group);C=[sum(pos[a][j] for a in group)/m for j in range(2)];I=.025*m+sum(math.dist(pos[a],C)**2 for a in group)
        ok &= near([body["M"],body["I"],body["w"],body["angle"]],[m,I,0,0]) and near(body["C"],C) and near(body["V"],v) and near(body["K"],.5*m*sum(x*x for x in v))
    return ok and near(z["K"],sum(b["K"] for b in z["bodies"]))
def evaluate(rows,configs):
    C={f"C{i}":True for i in range(1,6)};C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    assert [(r["id"],r["dt"]) for r in rows[1:]]==[(c["id"],dt) for c in configs for dt in (.001,.0005)]
    summary={};raw={}
    for r in rows[1:]:
        c=next(x for x in configs if x["id"]==r["id"]);id=c["id"];dt=r["dt"];ids=sorted(n["id"] for n in c["nodes"]);roles={a:next(n["role"] for n in c["nodes"] if n["id"]==a) for a in ids}
        edges=sorted([min(e["a"],e["b"]),max(e["a"],e["b"])] for e in c["edges"]);links=sorted(c["links"]);pos={n["id"]:n["p"] for n in c["nodes"]}|{"donor":c["donor"]};M=len(ids)
        P=[.1*(M+1),0];L=-.1*sum(p[1] for p in pos.values());touch={a:abs(math.dist(pos[a],pos["donor"])-.5)<=1e-8 for a in ids if roles[a]=="port"}
        initial_state=initial(c,roles);s=copy.deepcopy(initial_state);I=r["initial"]["bodies"][0]["I"]
        C["C1"] &= r["roles"]==roles and r["edges"]==edges and r["links"]==links and physical(r["initial"],pos,[[.1,0],[.1,0]],0,ids,P,L) and len(r["rounds"])==c["rounds"]
        C["C2"] &= r["initial_state"]==s
        counts=dict(intake=0,convert=0,transfer=0,basal=0,missed=0,repair=0);by_port={a:0 for a in touch};by_converter={a:0 for a in ids if roles[a]=="converter"}
        for i,rr in enumerate(r["rounds"],1):
            t=i*.02;ps={a:[p[0]+.1*t,p[1]] for a,p in pos.items()}
            C["C1"] &= rr["round"]==i and physical(rr["physical"],ps,[[.1,0],[.1,0]],t,ids,P,L)
            obs=rr["obs"];geo=rr["geometry"]
            C["C5"] &= set(obs)=={"touch","reserve_J"} and obs["touch"]==touch and near(obs["reserve_J"],.025*s["E"])
            C["C1"] &= set(geo["ports"])==set(touch) and all(near(g["native"],math.dist(pos[a],pos["donor"])-.5) and near(g["geometric"],math.dist(pos[a],pos["donor"])-.5) for a,g in geo["ports"].items()) and [g["edge"] for g in geo["links"]]==links and all(near(g["native"],0) and near(g["geometric"],0) for g in geo["links"]) and near(geo["relative_speed"],0)
            expected=reference(s,roles,links,touch,c["wear"],c["enabled"]);C["C2"] &= rr["events"]==expected and valid(s,initial_state)
            counts["intake"]+=sum(ok for _,ok in expected["intake"]);counts["convert"]+=sum(ok for _,ok in expected["converts"]);counts["transfer"]+=len(expected["accepted"]);counts["basal"]+=int(expected["basal"] is True);counts["missed"]+=int(expected["basal"] is False);counts["repair"]+=sum(ok for _,ok in expected["repairs"])
            for a,ok in expected["intake"]:by_port[a]+=ok
            for a,ok in expected["converts"]:by_converter[a]+=ok
        t=c["rounds"]*.02;ps={a:[p[0]+.1*t,p[1]] for a,p in pos.items()}
        C["C1"] &= physical(r["pre_probe"],ps,[[.1,0],[.1,0]],t,ids,P,L) and all(r[k]<=1e-8 for k in ("maxerr","maxP","maxL","maxpen"))
        C["C2"] &= r["pre_probe_state"]==s
        F=.2 if c["probe"] and s["E"]>=1 else 0.;T=.1;C0=[sum(pos[a][j] for a in ids)/M for j in range(2)];delta=[pos["donor"][j]-C0[j] for j in range(2)];dist=math.hypot(*delta);unit=[v/dist for v in delta];acc=[-F*v/M for v in unit];accd=[F*v for v in unit]
        W=.5*F*F*(1+1/M)*T*(T+dt);Kg=.5*F*F*(1+1/M)*T*T;heat=.025-W if F else 0
        endpos={a:[p[j]+([.1,0][j])*T+.5*(accd if a=="donor" else acc)[j]*T*(T+dt) for j in range(2)] for a,p in ps.items()};vels=[[.1+a[0]*T,a[1]*T] for a in (acc,accd)]
        final=copy.deepcopy(s);final["E"]-=int(F>0);p=r["probe"]
        C["C3"] &= physical(p["final"],endpos,vels,t+T,ids,P,L) and near(p["F"],F) and near(p["unit"],unit) and near(p["distance"],dist) and near(p["work"],W) and near(p["heat"],heat) and p["state"]==final and r["minbudget"]>=0 and near(r["residual"],Kg-W,1e-8) and r["maxE"]<=(.000005 if dt==.001 else .0000025)
        C["C4"] &= counts["intake"]<=c["x"] and counts["convert"]<=counts["intake"] and sum(by_port.values())==counts["intake"] and sum(by_converter.values())==counts["convert"]
        summary[id,dt]=dict(id=id,dt=dt,mass=M,I=I,counts=counts,by_port=by_port,by_converter=by_converter,touch=touch,pre=s,final=final,F=F,work=p["work"],residual=r["residual"],maxE=r["maxE"],displacement=[p["final"]["bodies"][0]["C"][j]-r["pre_probe"]["bodies"][0]["C"][j] for j in range(2)])
        raw[id,dt]={k:v for k,v in r.items() if k!="id"}
    for c in configs:
        id=c["id"]
        if summary[id,.001]["F"]:C["C3"] &= near(summary[id,.001]["residual"],2*summary[id,.0005]["residual"],1e-9)
    return C,summary,raw
def main():
    cfgpath=Path(sys.argv[5]) if len(sys.argv)>5 else Path(__file__).with_name("config.json")
    configs=[cfg(c) for c in json.loads(cfgpath.read_text())];rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()];C,summary,raw=evaluate(rows,configs)
    for dt in (.001,.0005):
        a=summary["line",dt];b=summary["elbow",dt];c=summary["short-path",dt];w=summary["line-wear",dt];rr=summary["remote",dt];bl=summary["blocked",dt];m=summary["multiport",dt];s=summary["multiport-single",dt];co=summary["competition",dt]
        for x in (a,b):C["C4"] &= [x["counts"][k] for k in ("intake","convert","basal","missed")]==[4,3,5,1] and x["pre"]["E"]==4 and x["mass"]==3
        C["C4"] &= near(a["I"],.575) and near(b["I"],.4083333333333333) and near(c["I"],b["I"]) and [c["counts"][k] for k in ("intake","convert","basal","missed")]==[6,6,6,0] and c["pre"]["E"]==12
        C["C4"] &= [w["counts"][k] for k in ("intake","convert","basal","missed","repair")]==[4,3,3,3,4] and w["pre"]["E"]==2 and w["pre"]["nodes"]["A"]["integrity"]==0 and w["pre"]["nodes"]["C"]["integrity"]==1 and w["pre"]["nodes"]["A"]["precursor"]==w["pre"]["nodes"]["C"]["precursor"]==0
        C["C4"] &= rr["counts"]["intake"]==rr["counts"]["convert"]==rr["counts"]["basal"]==0 and bl["counts"]["intake"]>0 and bl["counts"]["convert"]==bl["counts"]["basal"]==0
        C["C4"] &= co["by_port"]=={"A":1,"C":0} and co["counts"]["convert"]==co["counts"]["basal"]==1 and co["pre"]["E"]==2 and m["touch"]=={"A":True,"C":True} and s["touch"]=={"A":True} and raw["multiport",dt]==raw["multiport-reordered",dt]
        C["C5"] &= raw["multiport",dt]==raw["multiport-reordered",dt]
    # Inspect runtime source for case-name constants (not a security proof); manual review is still required.
    src=ast.parse(Path(__file__).with_name("run.py").read_text());names={c["id"] for c in configs}
    C["C5"] &= not any(isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value in names for n in ast.walk(src))
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]];C["C7"]=len(times)==2 and all(t<=10 and rss<=131072 for t,rss in times)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=list(summary.values()),timing=times),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
