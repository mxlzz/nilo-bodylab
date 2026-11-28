import copy, hashlib, json, math, platform, resource, time
from pathlib import Path
from controller import choose
ROOT=Path(__file__).resolve().parent
C=json.loads((ROOT/"config.json").read_text())
m=C["mass"]; q=C["q"]; eta=C["eta"]; p0=C["basal"]; cost=C["build_J_per_kg"]; cap=C["capacity"]
dot=lambda a,b:sum(x*y for x,y in zip(a,b))
norm=lambda a:math.hypot(*a)
def g(A):return [C["base_gamma"]+C["gain_Ns_per_m_per_kg"]*a for a in A]
def initial(c):
    R=c.get("R",C["R"]);P=c.get("P",C["P"])
    return dict(x=[0.,0.],v=[0.,0.],R=R,S=cap-R,P=P,A=[0.,0.],H=[0.,0.],Q=0.,D=0.,Wp=0.,Ws=0.,Wb=0.,B=0.,miss=0.,build=0.,J=[0.,0.],Jenv=[0.,0.],errors=[0.]*6,minstock=0.,maxu=0.,post_empty_active=0,events=[],trace={})
def summary(s):
    return {**{k:copy.deepcopy(s[k]) for k in ("x","v","R","S","P","A","H","Q","D","Wp","Ws","Wb","B","miss","build","J","Jenv")},"g":g(s["A"])}
def deposit(s,mode):
    # Only local accumulated signals and stocks; no case, probe or world coordinates.
    H=s["H"]; total=sum(H);d=0.;w=[0.,0.]
    if mode=="plastic" and total>=C["signal_threshold_J"]:
        d=min(C["max_deposit"],C["signal_gain_kg_per_J"]*total);w=[h/total for h in H]
    elif mode in ("balanced","specialist-x","specialist-y"):
        d=C["max_deposit"];w={"balanced":[.5,.5],"specialist-x":[1.,0.],"specialist-y":[0.,1.]}[mode]
    a=min(d,s["P"],q*s["R"]/cost) if norm(s["v"])<=C["rest_speed_max"] else 0.
    why="motion" if norm(s["v"])>C["rest_speed_max"] else ("no-demand" if d==0 else ("material" if s["P"]<=q*s["R"]/cost and s["P"]<d else ("energy" if q*s["R"]/cost<d else "full")))
    s["P"]-=a;dm=cost*a/q;s["R"]-=dm;s["S"]+=dm;s["Q"]+=cost*a;s["build"]+=cost*a
    s["A"]=[a*x for x in w];s["events"].append(dict(t=C["build_at"],demand=d,amount=a,weights=w,reason=why))
def check(s,c,u):
    R0=c.get("R",C["R"]);P0=c.get("P",C["P"])
    K=.5*m*dot(s["v"],s["v"])
    err=[max(abs(s["R"]+s["S"]-cap),abs(s["P"]+sum(s["A"])-P0),abs(m-(m-cap-P0+s["R"]+s["S"]+s["P"]+sum(s["A"])))),max(abs(m*v-j) for v,j in zip(s["v"],s["J"])),max(abs(a+b) for a,b in zip(s["J"],s["Jenv"])),abs(s["Ws"]-s["Wb"]-s["D"]),abs(q*s["R"]+K+s["Q"]+s["D"]-q*R0),abs(K-s["Wb"])]
    s["errors"]=[max(a,b) for a,b in zip(err,s["errors"])]
    s["minstock"]=min(s["minstock"],s["R"],s["S"],s["P"],*s["A"],*s["H"],s["D"],s["Q"],s["Wp"],s["B"],s["build"])
    s["maxu"]=max(s["maxu"],norm(u))
    if not all(math.isfinite(z) for z in (*s["x"],*s["v"],*err,s["R"],s["P"],*s["H"],*s["A"],s["Q"],s["D"])):raise ValueError("nonfinite")
def step(s,c,i,dt):
    t=i*dt
    if i==round(C["build_at"]/dt):
        s["trace"]["before"]=summary(s);deposit(s,c["mode"]);s["trace"]["after"]=summary(s)
    u=choose(t,C["history_vectors"][c["history"]],C["probe_vectors"][c["probe"]],C["history_end"],C["build_at"],C["probe_end"])
    eb=min(max(0.,q*s["R"]),p0*dt);s["R"]-=eb/q;s["S"]+=eb/q;s["Q"]+=eb;s["B"]+=eb;s["miss"]+=p0*dt-eb
    U=max(0.,eta*q*s["R"]);G=g(s["A"]);v=s["v"]
    if U<=1e-12:u=[0.,0.]
    a=sum(gi*ui*ui for gi,ui in zip(G,u));b=sum(gi*ui*vi for gi,ui,vi in zip(G,u,v))
    if a>0 and (a-b)*dt>U:
        root=math.sqrt(b*b+4*a*U/dt)
        alpha=(b+root)/(2*a) if b>=0 else 2*U/dt/(root-b)
        u=[alpha*ui for ui in u]
    if t>=C["build_at"] and norm(u)>0 and U<=1e-12:s["post_empty_active"]+=1
    F=[gi*(ui-vi) for gi,ui,vi in zip(G,u,v)]; ws=dot(F,u)*dt; wb=dot(F,v)*dt
    D=[gi*(ui-vi)**2*dt for gi,ui,vi in zip(G,u,v)];wp=max(0.,ws);dm=wp/(eta*q)
    s["R"]-=dm;s["S"]+=dm;s["Q"]+=wp*(1/eta-1)+max(0.,-ws);s["D"]+=sum(D);s["Ws"]+=ws;s["Wb"]+=wb;s["Wp"]+=wp
    if t<C["build_at"] and not c.get("signal_off"):s["H"]=[a+b for a,b in zip(s["H"],D)]
    s["v"]=[vi+fi*dt/m for vi,fi in zip(v,F)];s["x"]=[xi+vi*dt for xi,vi in zip(s["x"],s["v"])]
    s["J"]=[j+f*dt for j,f in zip(s["J"],F)];s["Jenv"]=[j-f*dt for j,f in zip(s["Jenv"],F)]
    check(s,c,u)
    if i+1==round(C["probe_end"]/dt):s["trace"]["probe"]=summary(s)
def reference(c):
    # Exact exponential solution for uncapped cases, separate from Euler and deposit().
    R=c.get("R",C["R"]);P=c.get("P",C["P"]);x=[0.,0.];v=[0.,0.];A=[0.,0.];H=[0.,0.];W=0.
    def segment(u,T,accumulate):
        nonlocal x,v,R,H,W
        gg=g(A);nv=[ui+(vi-ui)*math.exp(-gi*T/m) for ui,vi,gi in zip(u,v,gg)]
        x=[xi+ui*T+(vi-ui)*(-math.expm1(-gi*T/m))*m/gi for xi,ui,vi,gi in zip(x,u,v,gg)]
        w=[m*ui*(ni-vi) for ui,ni,vi in zip(u,nv,v)]
        if accumulate and not c.get("signal_off"):H=[hi+wi-.5*m*(ni*ni-vi*vi) for hi,wi,ni,vi in zip(H,w,nv,v)]
        W+=sum(w);R-=(p0*T+sum(w)/eta)/q;v=nv
    def snap():return dict(x=x[:],v=v[:],R=R,H=H[:],Wp=W,A=A[:],g=g(A))
    segment(C["history_vectors"][c["history"]],C["history_end"],True);segment([0.,0.],C["build_at"]-C["history_end"],True);out={"before":snap()}
    mode=c["mode"];hs=sum(H)
    if mode=="plastic" and hs>=C["signal_threshold_J"]:d=min(C["max_deposit"],C["signal_gain_kg_per_J"]*hs);w=[h/hs for h in H]
    elif mode in ("balanced","specialist-x","specialist-y"):d=C["max_deposit"];w={"balanced":[.5,.5],"specialist-x":[1,0],"specialist-y":[0,1]}[mode]
    else:d=0.;w=[0.,0.]
    a=min(d,P,R*q/cost) if norm(v)<=C["rest_speed_max"] else 0.;A=[a*wi for wi in w];R-=a*cost/q;out["after"]=snap()
    segment(C["probe_vectors"][c["probe"]],C["probe_end"]-C["build_at"],False);out["probe"]=snap()
    segment([0.,0.],C["end"]-C["probe_end"],False);out["final"]=snap();return out
def err(a,b):
    return max(abs(x-y) for x,y in zip(a,b)) if isinstance(a,list) else abs(a-b)
def run(c,dt):
    s=initial(c);N=round(C["end"]/dt);idx=round(4.996/dt);saved=None
    for i in range(N):
        if dt==C["dt"][-1] and i==idx:saved=copy.deepcopy(s)
        step(s,c,i,dt)
    s["trace"]["final"]=summary(s);replay=None
    if saved is not None:
        for i in range(idx,N):step(saved,c,i,dt)
        saved["trace"]["final"]=summary(saved);replay=saved==s
    ref=None
    if c["id"] not in ("empty","limited-energy"):
        exact=reference(c);ref={k:max(err(s["trace"][t][k],exact[t][k]) for t in exact) for k in ("x","v","R","H","Wp","A","g")}
    tr=s["trace"];axis=0 if c["probe"]=="x" else 1
    d=tr["probe"]["x"][axis]-tr["before"]["x"][axis];df=s["x"][axis]-tr["before"]["x"][axis]
    return dict(type="run",id=c["id"],dt=dt,steps=N,history=c["history"],probe=c["probe"],mode=c["mode"],state=s,ref=ref,replay=replay,displacement=d,relaxed_displacement=df,chemical=q*(c.get("R",C["R"])-s["R"]),probe_velocity=tr["probe"]["v"][axis])
def evaluate(rows):
    by={dt:{r["id"]:r for r in rows if r["dt"]==dt} for dt in C["dt"]};fine=by[C["dt"][-1]]
    C1=all(r["state"]["errors"][0]<=1e-10 and r["state"]["minstock"]>=-1e-10 and r["state"]["maxu"]<=.4+1e-12 and abs(r["state"]["build"]-cost*sum(r["state"]["A"]))<=1e-10 and all(r["state"]["trace"]["before"][k]==r["state"]["trace"]["after"][k] for k in ("x","v")) for r in rows)
    es=[max(max(r["state"]["errors"][4:]) for r in by[dt].values() if r["ref"] is not None) for dt in C["dt"]]
    re=[max(max(r["ref"][k] for k in ("x","v","H","Wp")) for r in by[dt].values() if r["ref"] is not None) for dt in C["dt"]]
    C2=all(max(r["state"]["errors"][1:4])<=1e-9 and max(r["state"]["errors"][4:])<=(.005 if r["dt"]==C["dt"][-1] else .02) for r in rows) and all(a[1]<=.65*a[0]+1e-10 and a[2]<=.65*a[1]+1e-10 for a in (es,re))
    C3=all(all(v<=dict(x=.002,v=.002,H=.002,Wp=.002,R=.0005,A=.0001,g=.01)[k] for k,v in r["ref"].items()) for r in fine.values() if r["ref"] is not None)
    for z in by.values():
        a=z["empty"]["state"];b=z["limited-energy"]["state"]
        C3=C3 and a["x"]==a["v"]==a["A"]==[0.,0.] and abs(a["miss"]-.19)<=1e-9 and abs(b["trace"]["after"]["R"])<=1e-10 and 0<sum(b["A"])<.04 and b["Wp"]==b["trace"]["before"]["Wp"] and b["post_empty_active"]==0 and b["miss"]>0
    modes=["plastic","fixed","balanced","specialist-x","specialist-y"];C4=C5=C6=True
    for z in by.values():
        for h in ("x","y"):
            for p in ("x","y"):
                group=[z[f"{h}-{p}-{mode}"] for mode in modes];a,b,c,d,e=group
                ai=0 if h=="x" else 1;A=a["state"]["A"]
                C4=C4 and abs(A[ai]-.04)<=1e-9 and abs(A[1-ai])<=1e-9
                other=z[f"{'y' if h=='x' else 'x'}-{'y' if p=='x' else 'x'}-plastic"]["state"]
                for k in ("x","v","H","A","R"):C4=C4 and err(a["state"][k],other[k][::-1] if isinstance(other[k],list) else other[k])<=1e-9
                pre=[r["state"]["trace"]["before"] for r in group];post=[r["state"]["trace"]["after"] for r in group]
                C5=C5 and all(t==pre[0] for t in pre) and all(abs(sum(t["A"])-.04)<=1e-9 and abs(t["build"]-.4)<=1e-9 and abs(t["R"]-post[0]["R"])<=1e-9 and abs(t["P"]-post[0]["P"])<=1e-9 for t in [post[i] for i in (0,2,3,4)]) and abs(post[1]["P"]-.04)<=1e-9 and abs(post[1]["R"]-post[0]["R"]-.04)<=1e-9
                spec=d if h=="x" else e
                C6=C6 and abs(a["displacement"]-spec["displacement"])<=1e-9 and ((a["displacement"]-c["displacement"]>=.01 and a["displacement"]-b["displacement"]>=.025) if h==p else c["displacement"]-a["displacement"]>=.01)
        C4=C4 and all(sum(z[k]["state"]["A"])==0 for k in ("idle","signal-off","no-precursor")) and all(err(z["signal-off"]["state"]["trace"]["before"][k],z["x-x-fixed"]["state"]["trace"]["before"][k])<=1e-9 for k in ("x","v","R","Q","D","Wp")) and all(err(z[k]["state"]["A"],[.0144,.0256])<=.0001 for k in ("reserved-diagonal","reserved-diagonal-x"))
        for r in z.values():
            s=r["state"];C4=C4 and len(s["events"])==1 and s["events"][0]["t"]==5 and sum(s["trace"]["before"]["A"])==0
            C5=C5 and s["A"]==s["trace"]["after"]["A"]==s["trace"]["probe"]["A"] and g(s["A"])==s["trace"]["after"]["g"]
    utility={}
    for mode in modes:
        group=[fine[f"{h}-{p}-{mode}"] for h in ("x","y") for p in ("x","y")]
        def agg(rs):
            return dict(mean_displacement=sum(r["displacement"] for r in rs)/len(rs),mean_chemical=sum(r["chemical"] for r in rs)/len(rs),efficiency=sum(r["displacement"] for r in rs)/sum(r["chemical"] for r in rs),worst=min(r["displacement"] for r in rs),mean_relaxed=sum(r["relaxed_displacement"] for r in rs)/len(rs))
        utility[mode]={"all":agg(group),"match":agg([r for r in group if r["history"]==r["probe"]]),"switch":agg([r for r in group if r["history"]!=r["probe"]])}
    u=utility["plastic"]["all"];fixed=utility["fixed"]["all"];alternatives=[utility[k]["all"] for k in modes[2:]]
    H2=all(u["mean_displacement"]>=1.05*a["mean_displacement"] for a in alternatives) and u["efficiency"]>=.95*max(a["efficiency"] for a in alternatives) and not(fixed["mean_displacement"]>=u["mean_displacement"] and fixed["efficiency"]>=u["efficiency"])
    C7=all(math.isfinite(v) for a in utility.values() for b in a.values() for v in b.values()) and all(r["chemical"]>0 for r in fine.values() if r["id"] in [f"{h}-{p}-{mode}" for h in ("x","y") for p in ("x","y") for mode in modes])
    C8=all(r["replay"] is True for r in fine.values())
    return [C1,C2,C3,C4,C5,C6,C7,C8],utility,H2,es,re
def main():
    t=time.perf_counter();rows=[run(c,dt) for c in C["cases"] for dt in C["dt"]];criteria,utility,H2,es,re=evaluate(rows);elapsed=time.perf_counter()-t;rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
    criteria.append(elapsed<30 and rss<256 and platform.python_version_tuple()[:2] in (("3","12"),("3","13")))
    sm=dict(type="summary",criteria={f"C{i+1}":bool(v) for i,v in enumerate(criteria)},passed=all(criteria),H1=all(criteria),H2=H2,utility=utility,energy_refinement=es,reference_refinement=re,max_errors=[max(r["state"]["errors"][i] for r in rows) for i in range(6)],runs=len(rows),steps=sum(r["steps"] for r in rows),replays=sum(r["replay"] is True for r in rows),elapsed_s=elapsed,rss_mib=rss,python=platform.python_version(),platform=platform.platform(),sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ("run.py","controller.py","config.json","protocol.md")})
    lines=[json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False) for x in [sm]+rows];raw="\n".join(lines)+"\n";(ROOT/"results.jsonl").write_text(raw);print("RESULT_SHA256="+hashlib.sha256(raw.encode()).hexdigest(),flush=True)
    for line in lines:print("RESULT_LINE="+line,flush=True)
    if not sm["passed"]:raise SystemExit(1)
if __name__=="__main__":main()
